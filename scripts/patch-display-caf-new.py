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

    # 5. libhwcomposer/hwc_copybit.cpp: do not align copybit dst width to 32.
    #    C8816D libadreno_utils compute_surface_padding() returns 540 for a
    #    540-wide Adreno 305 surface, so gralloc allocates 540-wide buffers
    #    (size 0x1fb000).  hwc_copybit used ALIGN(width,32)=544 while writing
    #    through PPP/copybit -> wrote 12KB past allocation -> mdpe_1 IOMMU
    #    faults at FAR 0x604000..0x606fe0.  Keep gralloc 540; use the real width.
    hc = os.path.join(root, 'libhwcomposer', 'hwc_copybit.cpp')
    replace_once(hc,
        '    buf.w = ALIGN(getWidth(hnd),32);',
        '    buf.w = getWidth(hnd);',
        'hwc_copybit clear width')
    replace_once(hc,
        '    dst.w = ALIGN(dstHandle->width, 32);',
        '    dst.w = dstHandle->width;',
        'hwc_copybit drawRect dst width')
    replace_once(hc,
        '    dst.w = ALIGN(fbHandle->width,32);',
        '    dst.w = fbHandle->width;',
        'hwc_copybit drawLayer dst width')
    replace_once(hc,
        '    dst.w = ALIGN(renderBuffer->width, 32);',
        '    dst.w = renderBuffer->width;',
        'hwc_copybit fillColor dst width')

    # 6. libgralloc & libgralloc-compat gpu.cpp: pad the allocation size.
    #    C8816D's MDP3 DMA over-fetches past the end of 540-stride RGBA
    #    buffers by up to ~0xd80 bytes (mdps_0 IOMMU faults at 0x2fb000 /
    #    0x4fb000..0x4fb000+0xd80).  Keep width/stride at 540 (what the
    #    Adreno GL driver expects) but add 16KB tail padding to the ION
    #    allocation so those last-line reads stay inside mapped memory.
    for rel in ('libgralloc/gpu.cpp', 'libgralloc-compat/gpu.cpp'):
        gp = os.path.join(root, rel)
        replace_once(gp,
            '    size = (bufferSize >= size)? bufferSize : size;\n',
            '    size = (bufferSize >= size)? bufferSize : size;\n'
            '    /* C8816D: ensure MDP3 DMA over-fetch stays inside the ION mapping */\n'
            '    size = ALIGN(size + 0x4000, (size_t)getpagesize());\n',
            rel + ' tail padding')

    print('All display-caf-new patches applied cleanly.')


if __name__ == '__main__':
    main()
