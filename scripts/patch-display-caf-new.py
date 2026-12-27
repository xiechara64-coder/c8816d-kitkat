#!/usr/bin/env python
# Patch CyanogenMod android_hardware_qcom_display-caf-new (cm-11.0) so it
# compiles cleanly against C8816D's JB 3.4.0 kernel UAPI headers (msm_mdp.h):
#   - No MSMFB_OVERLAY_PREPARE / struct mdp_overlay_list (fall back to
#     per-pipe MSMFB_OVERLAY_SET which mdp3_ctrl.c supports)
#   - No mdp_overlay.pipe_type / PIPE_TYPE_*
#   - No msmfb_metadata.data.secure_en / metadata_op_wb_secure
#   - No mdp_buf_sync.retire_fen_fd / MDP_BUF_SYNC_FLAG_RETIRE_FENCE
#
# Compatible with both Python 2.7 (ubuntu:14.04 build container) and Python 3.
import os
import sys


def replace_once(path, old, new, label):
    with open(path, 'rb') as f:
        raw = f.read().decode('utf-8')
    crlf = '\r\n' in raw
    text = raw.replace('\r\n', '\n')
    old_n = old.replace('\r\n', '\n')
    new_n = new.replace('\r\n', '\n')
    if new_n in text:
        print('SKIP (already patched): %s [%s]' % (path, label))
        return
    count = text.count(old_n)
    if count != 1:
        sys.stderr.write('ERROR: expected 1 match for [%s] in %s, got %d\n'
                         % (label, path, count))
        sys.exit(1)
    updated = text.replace(old_n, new_n, 1)
    if crlf:
        updated = updated.replace('\n', '\r\n')
    with open(path, 'wb') as f:
        f.write(updated.encode('utf-8'))
    print('PATCHED: %s [%s]' % (path, label))


def main():
    if len(sys.argv) != 2:
        sys.stderr.write('Usage: %s <path-to-display-caf-new>\n' % sys.argv[0])
        sys.exit(2)
    root = sys.argv[1]

    # 1. liboverlay/mdpWrapper.h: guard validateAndSet (MSMFB_OVERLAY_PREPARE)
    mw = os.path.join(root, 'liboverlay', 'mdpWrapper.h')
    replace_once(
        mw,
        '/* MSMFB_OVERLAY_PREPARE */\nbool validateAndSet(const int& fd, mdp_overlay_list& list);',
        '#ifdef MSMFB_OVERLAY_PREPARE\n/* MSMFB_OVERLAY_PREPARE */\nbool validateAndSet(const int& fd, mdp_overlay_list& list);\n#endif',
        'mdpWrapper decl',
    )
    replace_once(
        mw,
        'inline bool validateAndSet(const int& fd, mdp_overlay_list& list) {\n'
        '    ATRACE_CALL();\n'
        '    if (ioctl(fd, MSMFB_OVERLAY_PREPARE, &list) < 0) {\n'
        '        ALOGD_IF(IOCTL_DEBUG, "Failed to call ioctl MSMFB_OVERLAY_PREPARE "\n'
        '                "err=%s", strerror(errno));\n'
        '        return false;\n'
        '    }\n'
        '    return true;\n'
        '}',
        '#ifdef MSMFB_OVERLAY_PREPARE\n'
        'inline bool validateAndSet(const int& fd, mdp_overlay_list& list) {\n'
        '    ATRACE_CALL();\n'
        '    if (ioctl(fd, MSMFB_OVERLAY_PREPARE, &list) < 0) {\n'
        '        ALOGD_IF(IOCTL_DEBUG, "Failed to call ioctl MSMFB_OVERLAY_PREPARE "\n'
        '                "err=%s", strerror(errno));\n'
        '        return false;\n'
        '    }\n'
        '    return true;\n'
        '}\n'
        '#endif',
        'mdpWrapper impl',
    )

    # 2. liboverlay/overlayMdp.cpp: guard pipe_type and fall back to MSMFB_OVERLAY_SET
    om = os.path.join(root, 'liboverlay', 'overlayMdp.cpp')
    replace_once(
        om,
        'void MdpCtrl::setPipeType(const utils::eMdpPipeType& pType){\n'
        '    switch((int) pType){\n'
        '        case utils::OV_MDP_PIPE_RGB:\n'
        '            mOVInfo.pipe_type = PIPE_TYPE_RGB;\n'
        '            break;\n'
        '        case utils::OV_MDP_PIPE_VG:\n'
        '            mOVInfo.pipe_type = PIPE_TYPE_VIG;\n'
        '            break;\n'
        '        case utils::OV_MDP_PIPE_DMA:\n'
        '            mOVInfo.pipe_type = PIPE_TYPE_DMA;\n'
        '            break;\n'
        '        default:\n'
        '            mOVInfo.pipe_type = PIPE_TYPE_AUTO;\n'
        '            break;\n'
        '    }\n'
        '}',
        'void MdpCtrl::setPipeType(const utils::eMdpPipeType& pType){\n'
        '#ifdef PIPE_TYPE_AUTO\n'
        '    switch((int) pType){\n'
        '        case utils::OV_MDP_PIPE_RGB:\n'
        '            mOVInfo.pipe_type = PIPE_TYPE_RGB;\n'
        '            break;\n'
        '        case utils::OV_MDP_PIPE_VG:\n'
        '            mOVInfo.pipe_type = PIPE_TYPE_VIG;\n'
        '            break;\n'
        '        case utils::OV_MDP_PIPE_DMA:\n'
        '            mOVInfo.pipe_type = PIPE_TYPE_DMA;\n'
        '            break;\n'
        '        default:\n'
        '            mOVInfo.pipe_type = PIPE_TYPE_AUTO;\n'
        '            break;\n'
        '    }\n'
        '#else\n'
        '    (void)pType;\n'
        '#endif\n'
        '}',
        'overlayMdp setPipeType',
    )
    replace_once(
        om,
        'bool MdpCtrl::validateAndSet(MdpCtrl* mdpCtrlArray[], const int& count,\n'
        '        const int& fbFd) {\n'
        '    mdp_overlay* ovArray[count];\n'
        '    memset(&ovArray, 0, sizeof(ovArray));\n'
        '\n'
        '    for(int i = 0; i < count; i++) {\n'
        '        ovArray[i] = &mdpCtrlArray[i]->mOVInfo;\n'
        '    }\n'
        '\n'
        '    struct mdp_overlay_list list;\n'
        '    memset(&list, 0, sizeof(struct mdp_overlay_list));\n'
        '    list.num_overlays = count;\n'
        '    list.overlay_list = ovArray;\n'
        '\n'
        '   int (*fnProgramScale)(struct mdp_overlay_list *) =\n'
        '        Overlay::getFnProgramScale();\n'
        '    if(fnProgramScale) {\n'
        '        fnProgramScale(&list);\n'
        '    }\n'
        '\n'
        '    if(!mdp_wrapper::validateAndSet(fbFd, list)) {\n'
        '        /* No dump for failure due to insufficient resource */\n'
        '        if(errno != E2BIG) {\n'
        '            mdp_wrapper::dump("Bad ov dump: ",\n'
        '                *list.overlay_list[list.processed_overlays]);\n'
        '        }\n'
        '        return false;\n'
        '    }\n'
        '\n'
        '    return true;\n'
        '}',
        'bool MdpCtrl::validateAndSet(MdpCtrl* mdpCtrlArray[], const int& count,\n'
        '        const int& fbFd) {\n'
        '#ifdef MSMFB_OVERLAY_PREPARE\n'
        '    mdp_overlay* ovArray[count];\n'
        '    memset(&ovArray, 0, sizeof(ovArray));\n'
        '\n'
        '    for(int i = 0; i < count; i++) {\n'
        '        ovArray[i] = &mdpCtrlArray[i]->mOVInfo;\n'
        '    }\n'
        '\n'
        '    struct mdp_overlay_list list;\n'
        '    memset(&list, 0, sizeof(struct mdp_overlay_list));\n'
        '    list.num_overlays = count;\n'
        '    list.overlay_list = ovArray;\n'
        '\n'
        '   int (*fnProgramScale)(struct mdp_overlay_list *) =\n'
        '        Overlay::getFnProgramScale();\n'
        '    if(fnProgramScale) {\n'
        '        fnProgramScale(&list);\n'
        '    }\n'
        '\n'
        '    if(!mdp_wrapper::validateAndSet(fbFd, list)) {\n'
        '        /* No dump for failure due to insufficient resource */\n'
        '        if(errno != E2BIG) {\n'
        '            mdp_wrapper::dump("Bad ov dump: ",\n'
        '                *list.overlay_list[list.processed_overlays]);\n'
        '        }\n'
        '        return false;\n'
        '    }\n'
        '\n'
        '    return true;\n'
        '#else\n'
        '    for (int i = 0; i < count; i++) {\n'
        '        if (!mdp_wrapper::setOverlay(fbFd, mdpCtrlArray[i]->mOVInfo)) {\n'
        '            ALOGE("%s: MSMFB_OVERLAY_SET fallback failed at i=%d",\n'
        '                    __FUNCTION__, i);\n'
        '            return false;\n'
        '        }\n'
        '    }\n'
        '    return true;\n'
        '#endif\n'
        '}',
        'overlayMdp validateAndSet',
    )

    # 3. liboverlay/overlayWriteback.cpp: guard metadata_op_wb_secure / secure_en
    ow = os.path.join(root, 'liboverlay', 'overlayWriteback.cpp')
    replace_once(
        ow,
        'bool Writeback::setSecure(bool isSecure) {\n'
        '    if(isSecure != mSecure) {\n'
        '        // Call IOCTL to set WB interface as secure\n'
        '        struct msmfb_metadata metadata;\n'
        '        memset(&metadata, 0 , sizeof(metadata));\n'
        '        metadata.op = metadata_op_wb_secure;\n'
        '        metadata.data.secure_en = isSecure;\n'
        '        if (ioctl(mFd.getFD(), MSMFB_METADATA_SET, &metadata) < 0) {\n'
        '            ALOGE("Error setting MDP WB secure");\n'
        '            return false;\n'
        '        }\n'
        '        mSecure = isSecure;\n'
        '    }\n'
        '    return true;\n'
        '}',
        'bool Writeback::setSecure(bool isSecure) {\n'
        '#ifdef MSMFB_OVERLAY_PREPARE\n'
        '    if(isSecure != mSecure) {\n'
        '        // Call IOCTL to set WB interface as secure\n'
        '        struct msmfb_metadata metadata;\n'
        '        memset(&metadata, 0 , sizeof(metadata));\n'
        '        metadata.op = metadata_op_wb_secure;\n'
        '        metadata.data.secure_en = isSecure;\n'
        '        if (ioctl(mFd.getFD(), MSMFB_METADATA_SET, &metadata) < 0) {\n'
        '            ALOGE("Error setting MDP WB secure");\n'
        '            return false;\n'
        '        }\n'
        '        mSecure = isSecure;\n'
        '    }\n'
        '    return true;\n'
        '#else\n'
        '    (void)isSecure;\n'
        '    ALOGE("Writeback::setSecure unsupported on JB 3.4.0 kernel headers");\n'
        '    return false;\n'
        '#endif\n'
        '}',
        'overlayWriteback setSecure',
    )

    # 4. libhwcomposer/hwc_utils.cpp: guard retire_fen_fd / MDP_BUF_SYNC_FLAG_RETIRE_FENCE
    hu = os.path.join(root, 'libhwcomposer', 'hwc_utils.cpp')
    replace_once(
        hu,
        '    data.rel_fen_fd = &releaseFd;\n'
        '    data.retire_fen_fd = &retireFd;\n'
        '    data.flags = MDP_BUF_SYNC_FLAG_RETIRE_FENCE;',
        '    data.rel_fen_fd = &releaseFd;\n'
        '#ifdef MDP_BUF_SYNC_FLAG_RETIRE_FENCE\n'
        '    data.retire_fen_fd = &retireFd;\n'
        '    data.flags = MDP_BUF_SYNC_FLAG_RETIRE_FENCE;\n'
        '#endif',
        'hwc_utils retire_fen_fd',
    )

    # 5. libgralloc{,-compat}/alloc_controller.cpp: do not let the old
    #    libadreno_utils compute_surface_padding() overwrite the 32px-aligned
    #    width with a smaller value.  On this Adreno 305, a 540-wide surface
    #    gives padded width 540 (not 544); HWC/kernel still use stride 544,
    #    so PPP writes past the 0x1fb000-byte buffer and triggers mdpe_1
    #    IOMMU faults (FAR 0x604000..0x606fe0).  Keep ALIGN(width,32).
    # kern_alloc_padding_guard
    old_padding = (
        '                int surface_tile_height = 1;   // Linear surface\n'
        '                aligned_w = LINK_adreno_compute_padding(width, bpp,\n'
        '                                     surface_tile_height, raster_mode,\n'
        '                                     padding_threshold);\n'
    )
    new_padding = (
        '                int surface_tile_height = 1;   // Linear surface\n'
        '                int padded_w = LINK_adreno_compute_padding(width, bpp,\n'
        '                                     surface_tile_height, raster_mode,\n'
        '                                     padding_threshold);\n'
        '                aligned_w = (padded_w > aligned_w) ? padded_w : aligned_w;\n'
    )
    for sub in ('libgralloc', 'libgralloc-compat'):
        replace_once(os.path.join(root, sub, 'alloc_controller.cpp'),
                     old_padding, new_padding,
                     sub + ' alloc_controller keep 32px aligned_w')

    print('All display-caf-new patches applied cleanly.')


if __name__ == '__main__':
    main()
