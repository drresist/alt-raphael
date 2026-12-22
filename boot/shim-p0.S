/* SPDX-License-Identifier: MIT */
/*
 * Adapted from omaxiaomi9t (device/raphael/shim.S, commit 50224135…).
 * AltRaphael adds RAPHAEL_BIG_IMAGE for the 6.16.9-alt-ram kernel: its
 * image_size is 0x7f0000, so the entry stub moves to 0x800000 and the
 * staged DTB to 0x900000. RAPHAEL_P0 is the larger full-config-image
 * layout for stage 8 (image_size 0x21b0000): stub +0x2200000, DTB
 * +0x2300000, 0x2500000-byte staging window. The small-image path is
 * unchanged.
 *
 * ABL on raphael applies the partition DTBO to the soc DTB and does not jump
 * when that overlay fails. This Image is what ABL enters (x0 = overlaid stock
 * FDT, MMU off). It chain-loads the port kernel from the ramdisk and passes
 * the mainline raphael DTB, which is the one that creates ttyGS0.
 *
 * Ramdisk header, little-endian: magic OMR1, kernel/dtb/cpio sizes, then
 * their offsets and the total length. The mainline DTB already has 8-byte
 * linux,initrd-start/end properties; only those values are rewritten.
 * The port kernel is copied to a 2 MiB-aligned DRAM window that misses the
 * shim, the ramdisk, and the no-map regions. Its DTB is 8 MiB later.
 * x5 of stage is a destination override for the host test; the phone passes 0.
 */

#ifdef RAPHAEL_P0
#define ALT_STUB_OFFSET 0x2200000
#define ALT_DTB_OFFSET 0x2300000
#elif defined(RAPHAEL_BIG_IMAGE)
#define ALT_STUB_OFFSET 0x800000
#define ALT_DTB_OFFSET 0x900000
#else
#define ALT_STUB_OFFSET 0x700000
#define ALT_DTB_OFFSET 0x800000
#endif

#ifdef HOST_TEST
.global stage
.global _stage
.global walk
.global _walk
.global choose_base
.global _choose_base
.global apply
.global _apply
.global plant_marks
.global _plant_marks
#endif

.text
image_base:
	b	primary
	.long	0
	.quad	0
	.quad	0
	.quad	10
	.quad	0
	.quad	0
	.quad	0
	.byte	0x41, 0x52, 0x4d, 0x64
	.long	0

primary:
	/* ABL passes the overlaid FDT in x0. Keep it across the splash fill. */
	mov	x21, x0
	/* Paint before the slow copy. 1080x2340x4 is about 10 MiB; 8 MiB covers most of it. */
	mov	x0, #0x9c000000
	mov	x1, #0x800000
	mov	x2, #-1
paint:
	stp	x2, x2, [x0], #16
	subs	x1, x1, #16
	b.ne	paint
	adr	x5, _end
	add	x5, x5, #0x800
	bic	x5, x5, #15
	mov	sp, x5
	sub	sp, sp, #32
	mov	x0, x21
	adr	x1, image_base
	adr	x2, _end
	add	x2, x2, #0x1000
	add	x3, sp, #0
	add	x4, sp, #8
	mov	x5, #0
	bl	stage
	cbnz	w0, hang
	ldr	x19, [sp]
	ldr	x20, [sp, #8]
	add	sp, sp, #32
	/* The small Image has fixed color-mark sites. The big Image does not. */
#ifdef RAPHAEL_P0
	/* Full-config Image for stage 8; it does not plant small marks. */
	mov	w0, #0
#elif defined(RAPHAEL_BIG_IMAGE)
	mov	w0, #0
#else
	mov	x0, x19
	bl	plant_marks
#endif
	cbnz	w0, hang
	/* Plant the cache-clean stub after image_size and before the staged DTB. */
	ldr	x1, [x19, #16]
#ifdef RAPHAEL_P0
	mov	x2, #0x21f0000
#elif defined(RAPHAEL_BIG_IMAGE)
	mov	x2, #0x7f0000
#else
	mov	x2, #0x6f0000
#endif
	cmp	x1, x2
	b.hi	hang
	adr	x1, entry_stub
	adr	x2, entry_stub_end
	mov	x3, #ALT_STUB_OFFSET
	add	x3, x19, x3
	mov	x5, x3
stub_copy:
	ldrb	w6, [x1], #1
	strb	w6, [x3], #1
	cmp	x1, x2
	b.ne	stub_copy
	/* Last word of the stub branches back to the kernel's real entry. */
	sub	x3, x3, #4
	add	x6, x19, #4
	sub	x6, x6, x3
	asr	x6, x6, #2
	and	x6, x6, #0x03ffffff
	mov	w7, #0x14000000
	orr	w7, w7, w6
	str	w7, [x3]
	/* Kernel code0 is a nop. Branch to the stub planted above. */
	mov	x6, #ALT_STUB_OFFSET
	lsr	x6, x6, #2
	mov	w7, #0x14000000
	orr	w7, w7, w6
	str	w7, [x19]
	mov	x0, x19
	mov	x1, x5
	add	x1, x1, #0x400
	bl	clean_range
	mov	x0, x20
	add	x1, x20, #0x40000
	bl	clean_range
	mov	x4, x19
	mov	x0, x20
	mov	x1, #0
	mov	x2, #0
	mov	x3, #0
	br	x4

/* Runs as the kernel's first instruction. Black means that fetch worked.
 * Clean every cache level before clearing SCTLR.C. Dropping C without a
 * set/way clean leaves dirty lines that are written back over the page
 * tables once the MMU turns on.
 */
entry_stub:
	mov	x9, x0
	mov	x2, #0
	movk	x2, #0xff00, lsl #16
	movk	x2, #0xff00, lsl #48
	mov	x0, #0x9c000000
	mov	x1, #0x800000
entry_paint:
	stp	x2, x2, [x0], #16
	subs	x1, x1, #16
	b.ne	entry_paint
	mrs	x0, clidr_el1
	and	x3, x0, #0x7000000
	lsr	x3, x3, #23
	cbz	x3, flush_done
	mov	x10, #0
flush_level:
	add	x2, x10, x10, lsr #1
	lsr	x1, x0, x2
	and	x1, x1, #7
	cmp	x1, #2
	b.lt	flush_skip
	msr	csselr_el1, x10
	isb
	mrs	x1, ccsidr_el1
	and	x2, x1, #7
	add	x2, x2, #4
	mov	x4, #0x3ff
	and	x4, x4, x1, lsr #3
	clz	w5, w4
	mov	x7, #0x7fff
	and	x7, x7, x1, lsr #13
flush_way:
	mov	x13, x4
flush_set:
	lsl	x6, x13, x5
	orr	x11, x10, x6
	lsl	x6, x7, x2
	orr	x11, x11, x6
	dc	cisw, x11
	subs	x13, x13, #1
	b.ge	flush_set
	subs	x7, x7, #1
	b.ge	flush_way
flush_skip:
	add	x10, x10, #2
	cmp	x3, x10
	b.gt	flush_level
flush_done:
	dsb	sy
	ic	iallu
	dsb	sy
	isb
	mrs	x10, CurrentEL
	cmp	x10, #8
	b.ne	entry_el1
	mrs	x10, sctlr_el2
	bic	x10, x10, #1
	bic	x10, x10, #4
	bic	x10, x10, #0x1000
	msr	sctlr_el2, x10
	b	entry_join
entry_el1:
	mrs	x10, sctlr_el1
	bic	x10, x10, #1
	bic	x10, x10, #4
	bic	x10, x10, #0x1000
	msr	sctlr_el1, x10
entry_join:
	isb
	mov	x0, x9
	mov	x1, #0
	mov	x2, #0
	mov	x3, #0
	b	.	/* primary patches this to kernel+4 */
entry_stub_end:
hang:
	/* Magenta 0xFFFF00FF in both lanes: stage stopped before the kernel. */
	mov	x2, #0xff
	movk	x2, #0xffff, lsl #16
	movk	x2, #0xff, lsl #32
	movk	x2, #0xffff, lsl #48
	bl	paint_screen
hang_loop:
	b	hang_loop

/* x2 is two identical 32-bit pixels. Covers most of the 1080x2340 splash. */
paint_screen:
	mov	x0, #0x9c000000
	mov	x1, #0x800000
paint_loop:
	stp	x2, x2, [x0], #16
	subs	x1, x1, #16
	b.ne	paint_loop
	ret

/* x0 start, x1 end. Clean to the point of coherency before the kernel runs. */
clean_range:
	mrs	x2, ctr_el0
	ubfx	x3, x2, #16, #4
	mov	x5, #4
	lsl	x5, x5, x3
	sub	x5, x5, #1
	bic	x0, x0, x5
	add	x5, x5, #1
clean_line:
	dc	civac, x0
	add	x0, x0, x5
	cmp	x0, x1
	b.lo	clean_line
	dsb	sy
	ic	iallu
	dsb	sy
	isb
	ret

/* x0 is the port Image. Checks three pre-MMU instructions, then plants
 * direct branches into the Image's zero gap. Green, magenta, then white
 * are primary_entry, init_kernel_el, and __enable_mmu. Returns 0, or 1
 * with the Image unchanged. Framebuffer stores after the MMU is on are
 * not this path: that address is not in the idmap.
 */
plant_marks:
_plant_marks:
	stp	x29, x30, [sp, #-48]!
	stp	x19, x20, [sp, #16]
	stp	x21, x22, [sp, #32]
	mov	x19, x0
	mov	x1, #0x5088
	movk	x1, #0x3e, lsl #16
	ldr	w2, [x19, x1]
	mov	w3, #0x4b3d
	movk	w3, #0x9400, lsl #16
	cmp	w2, w3
	b.ne	plant_fail
	mov	x1, #0x50e4
	movk	x1, #0x3e, lsl #16
	ldr	w2, [x19, x1]
	mov	w3, #0x0004
	movk	w3, #0x9400, lsl #16
	cmp	w2, w3
	b.ne	plant_fail
	mov	x1, #0x5618
	movk	x1, #0x3e, lsl #16
	ldr	w2, [x19, x1]
	mov	w3, #0xffd0
	movk	w3, #0x97ff, lsl #16
	cmp	w2, w3
	b.ne	plant_fail
	adr	x1, mark_enter
	adr	x2, mark_enter_end
	add	x3, x19, #0x100
	bl	plant_copy
	adr	x1, mark_el
	adr	x2, mark_el_end
	add	x3, x19, #0x200
	bl	plant_copy
	adr	x1, mark_mmu
	adr	x2, mark_mmu_end
	add	x3, x19, #0x300
	bl	plant_copy
	mov	x0, #0x5088
	movk	x0, #0x3e, lsl #16
	add	x0, x19, x0
	add	x1, x19, #0x100
	bl	plant_branch
	mov	x0, #0x50e4
	movk	x0, #0x3e, lsl #16
	add	x0, x19, x0
	add	x1, x19, #0x200
	bl	plant_branch
	mov	x0, #0x5618
	movk	x0, #0x3e, lsl #16
	add	x0, x19, x0
	add	x1, x19, #0x300
	bl	plant_branch
	mov	w0, #0
	b	plant_out
plant_fail:
	mov	w0, #1
plant_out:
	ldp	x21, x22, [sp, #32]
	ldp	x19, x20, [sp, #16]
	ldp	x29, x30, [sp], #48
	ret

plant_copy:
	ldrb	w4, [x1], #1
	strb	w4, [x3], #1
	cmp	x1, x2
	b.ne	plant_copy
	ret

plant_branch:
	sub	x2, x1, x0
	asr	x2, x2, #2
	and	x2, x2, #0x03ffffff
	mov	w3, #0x14000000
	orr	w3, w3, w2
	str	w3, [x0]
	ret

/* Each mark keeps x0-x3, paints, and branches with LR already set.
 * The self offset is the file offset where plant_marks copies it.
 */
mark_enter:
	adr	x16, mark_enter
	mov	x17, #0x100
	sub	x15, x16, x17
	mov	x9, x0
	mov	x10, x1
	mov	x11, x2
	mov	x12, x3
	mov	x13, #0xff00
	movk	x13, #0xff00, lsl #16
	movk	x13, #0xff00, lsl #32
	movk	x13, #0xff00, lsl #48
	mov	x14, #0x9c000000
	mov	x17, #0x800000
mark_enter_paint:
	stp	x13, x13, [x14], #16
	subs	x17, x17, #16
	b.ne	mark_enter_paint
	mov	x17, #0x1000
mark_enter_hold:
	subs	x17, x17, #1
	b.ne	mark_enter_hold
	mov	x0, x9
	mov	x1, x10
	mov	x2, x11
	mov	x3, x12
	mov	x17, #0x508c
	movk	x17, #0x3e, lsl #16
	add	x30, x15, x17
	mov	x17, #0x7d7c
	movk	x17, #0x3f, lsl #16
	add	x17, x15, x17
	br	x17
mark_enter_end:

mark_el:
	adr	x16, mark_el
	mov	x17, #0x200
	sub	x15, x16, x17
	mov	x9, x0
	mov	x10, x1
	mov	x11, x2
	mov	x12, x3
	mov	x13, #0xff
	movk	x13, #0xffff, lsl #16
	movk	x13, #0xff, lsl #32
	movk	x13, #0xffff, lsl #48
	mov	x14, #0x9c000000
	mov	x17, #0x800000
mark_el_paint:
	stp	x13, x13, [x14], #16
	subs	x17, x17, #16
	b.ne	mark_el_paint
	mov	x17, #0x1000
mark_el_hold:
	subs	x17, x17, #1
	b.ne	mark_el_hold
	mov	x0, x9
	mov	x1, x10
	mov	x2, x11
	mov	x3, x12
	mov	x17, #0x50e8
	movk	x17, #0x3e, lsl #16
	add	x30, x15, x17
	mov	x17, #0x50f4
	movk	x17, #0x3e, lsl #16
	add	x17, x15, x17
	br	x17
mark_el_end:

mark_mmu:
	adr	x16, mark_mmu
	mov	x17, #0x300
	sub	x15, x16, x17
	mov	x9, x0
	mov	x10, x1
	mov	x11, x2
	mov	x12, x3
	mov	x13, #0xffff
	movk	x13, #0xffff, lsl #16
	movk	x13, #0xffff, lsl #32
	movk	x13, #0xffff, lsl #48
	mov	x14, #0x9c000000
	mov	x17, #0x800000
mark_mmu_paint:
	stp	x13, x13, [x14], #16
	subs	x17, x17, #16
	b.ne	mark_mmu_paint
	mov	x17, #0x1000
mark_mmu_hold:
	subs	x17, x17, #1
	b.ne	mark_mmu_hold
	mov	x0, x9
	mov	x1, x10
	mov	x2, x11
	mov	x3, x12
	mov	x17, #0x561c
	movk	x17, #0x3e, lsl #16
	add	x30, x15, x17
	mov	x17, #0x5558
	movk	x17, #0x3e, lsl #16
	add	x17, x15, x17
	br	x17
mark_mmu_end:

/* x0 fdt, x1 self0, x2 self1, x3 kernel_out, x4 dtb_out, x5 dest or 0.
 * Returns 0 and writes the kernel and mainline DTB addresses. */
stage:
_stage:
	stp	x29, x30, [sp, #-112]!
	stp	x19, x20, [sp, #16]
	stp	x21, x22, [sp, #32]
	stp	x23, x24, [sp, #48]
	stp	x25, x26, [sp, #64]
	stp	x27, x28, [sp, #80]
	mov	x19, x0
	mov	x20, x1
	mov	x21, x2
	mov	x22, x3
	mov	x23, x4
	mov	x27, x5
	add	x1, sp, #96
	bl	walk
	cbz	x0, stage_fail
	ldr	x1, [sp, #96]
	cbz	x1, stage_fail
	bl	load_be64
	mov	x24, x0
	ldr	x0, [sp, #96]
	bl	load_be64
	mov	x25, x0
	cbz	x24, stage_fail
	cmp	x25, x24
	b.ls	stage_fail
	ldr	w7, [x24]
	mov	w8, #0x4d4f
	movk	w8, #0x3152, lsl #16
	cmp	w7, w8
	b.ne	stage_fail
	ldr	w9, [x24, #28]
	sub	x10, x25, x24
	cmp	x10, x9
	b.lo	stage_fail
	sub	x11, x10, x9
	cmp	x11, #0x10000
	b.hi	stage_fail
	ldr	w11, [x24, #4]
	ldr	w12, [x24, #16]
	cmp	w12, #32
	b.lo	stage_fail
	add	w13, w12, w11
	cmp	w13, w9
	b.hi	stage_fail
	ldr	w11, [x24, #8]
	ldr	w14, [x24, #20]
	cmp	w14, w13
	b.lo	stage_fail
	add	w13, w14, w11
	cmp	w13, w9
	b.hi	stage_fail
	ldr	w11, [x24, #12]
	ldr	w14, [x24, #24]
	cmp	w14, w13
	b.lo	stage_fail
	add	w13, w14, w11
	cmp	w13, w9
	b.hi	stage_fail
	cbnz	x27, stage_dest
	mov	x0, x20
	mov	x1, x21
	mov	x2, x24
	mov	x3, x25
	bl	choose_base
	cbz	x0, stage_fail
	mov	x27, x0
stage_dest:
	ldr	w1, [x24, #4]
	ldr	w9, [x24, #16]
	add	x0, x24, x9
	ldr	w3, [x24, #8]
	ldr	w9, [x24, #20]
	add	x2, x24, x9
	ldr	w9, [x24, #12]
	ldr	w10, [x24, #24]
	add	x4, x24, x10
	add	x5, x4, x9
	mov	x6, x27
	mov	x26, x27
	bl	apply
	cbz	x0, stage_fail
	str	x26, [x22]
	str	x0, [x23]
	mov	w0, #0
	b	stage_ret
stage_fail:
	mov	w0, #1
stage_ret:
	ldp	x27, x28, [sp, #80]
	ldp	x25, x26, [sp, #64]
	ldp	x23, x24, [sp, #48]
	ldp	x21, x22, [sp, #32]
	ldp	x19, x20, [sp, #16]
	ldp	x29, x30, [sp], #112
	ret

/* x0 dest, x1 src, x2 length. */
copy:
_copy:
	cbz	x2, copy_done
copy_loop:
	ldrb	w3, [x1], #1
	strb	w3, [x0], #1
	subs	x2, x2, #1
	b.ne	copy_loop
copy_done:
	ret

/* x0 kernel, x1 klen, x2 dtb, x3 dlen, x4 cpio, x5 cpio_end, x6 dest.
 * Returns the staged DTB, or 0. */
apply:
_apply:
	stp	x29, x30, [sp, #-112]!
	stp	x19, x20, [sp, #16]
	stp	x21, x22, [sp, #32]
	stp	x23, x24, [sp, #48]
	stp	x25, x26, [sp, #64]
	stp	x27, x28, [sp, #80]
	mov	x19, x0
	mov	x20, x1
	mov	x21, x2
	mov	x22, x3
	mov	x23, x4
	mov	x24, x5
	mov	x25, x6
	mov	x27, #ALT_DTB_OFFSET
#ifdef RAPHAEL_P0
	mov	x28, #0x2200000
#else
	mov	x28, #0x800000
#endif
	cbz	x20, apply_fail
	cmp	x20, x28
	b.hi	apply_fail
	cbz	x22, apply_fail
	cmp	x22, #0x200000
	b.hi	apply_fail
	mov	x0, x25
	mov	x1, x19
	mov	x2, x20
	bl	copy
	add	x0, x25, x27
	mov	x1, x21
	mov	x2, x22
	bl	copy
	add	x0, x25, x27
	add	x1, sp, #96
	bl	walk
	cbz	x0, apply_fail
	ldr	x1, [sp, #96]
	cbz	x1, apply_fail
	mov	x26, x0
	mov	x0, x1
	mov	x1, x24
	bl	store_be64
	mov	x0, x26
	mov	x1, x23
	bl	store_be64
	add	x0, x25, x27
	b	apply_ret
apply_fail:
	mov	x0, #0
apply_ret:
	ldp	x27, x28, [sp, #80]
	ldp	x25, x26, [sp, #64]
	ldp	x23, x24, [sp, #48]
	ldp	x21, x22, [sp, #32]
	ldp	x19, x20, [sp, #16]
	ldp	x29, x30, [sp], #112
	ret

/* x0 self0, x1 self1, x2 ramdisk0, x3 ramdisk1. Returns a base or 0. */
choose_base:
_choose_base:
	adr	x16, candidates
choose_next:
	ldr	x4, [x16], #8
	cbz	x4, choose_none
#ifdef RAPHAEL_P0
	mov	x5, #0x2500000
#else
	mov	x5, #0xa00000
#endif
	add	x5, x4, x5
	cmp	x4, x1
	b.hs	choose_self_ok
	cmp	x5, x0
	b.hi	choose_next
choose_self_ok:
	cmp	x4, x3
	b.hs	choose_rd_ok
	cmp	x5, x2
	b.hi	choose_next
choose_rd_ok:
	adr	x17, reserved
choose_res:
	ldr	x6, [x17], #8
	ldr	x7, [x17], #8
	cbz	x6, choose_take
	cmp	x4, x7
	b.hs	choose_res
	cmp	x5, x6
	b.hi	choose_next
	b	choose_res
choose_take:
	mov	x0, x4
	ret
choose_none:
	mov	x0, #0
	ret

/* x0 = fdt, x1 = pointer that receives the end property address.
 * Returns the start property address, or 0. */
walk:
_walk:
	stp	x29, x30, [sp, #-96]!
	str	x1, [sp, #64]
	ldr	w2, [x0]
	rev	w2, w2
	mov	w3, #0xfeed
	movk	w3, #0xd00d, lsl #16
	cmp	w2, w3
	b.ne	walk_fail
	ldr	w2, [x0, #4]
	rev	w2, w2
	add	x2, x0, x2
	str	x2, [sp, #88]
	ldr	w2, [x0, #8]
	rev	w2, w2
	ldr	w3, [x0, #12]
	rev	w3, w3
	add	x2, x0, x2
	str	x2, [sp, #16]
	add	x3, x0, x3
	str	x3, [sp, #24]
	str	xzr, [sp, #32]
	mov	x2, #-1
	str	x2, [sp, #40]
	str	xzr, [sp, #48]
	str	xzr, [sp, #56]
walk_token:
	ldr	x4, [sp, #16]
	ldr	x5, [sp, #88]
	add	x6, x4, #4
	cmp	x6, x5
	b.hi	walk_fail
	ldr	w2, [x4], #4
	str	x4, [sp, #16]
	rev	w2, w2
	cmp	w2, #1
	b.eq	walk_begin
	cmp	w2, #2
	b.eq	walk_endn
	cmp	w2, #3
	b.eq	walk_prop
	cmp	w2, #4
	b.eq	walk_token
	cmp	w2, #9
	b.eq	walk_done
	b	walk_fail
walk_begin:
	ldr	x0, [sp, #16]
	adr	x1, chosen_name
	bl	streq
	ldr	x4, [sp, #32]
	cmp	w0, #0
	b.ne	walk_begin_depth
	add	x5, x4, #1
	str	x5, [sp, #40]
walk_begin_depth:
	add	x4, x4, #1
	str	x4, [sp, #32]
	ldr	x0, [sp, #16]
	bl	skip_name
	str	x0, [sp, #16]
	b	walk_token
walk_endn:
	ldr	x4, [sp, #32]
	ldr	x5, [sp, #40]
	cmp	x4, x5
	b.ne	walk_end_depth
	mov	x5, #-1
	str	x5, [sp, #40]
walk_end_depth:
	sub	x4, x4, #1
	str	x4, [sp, #32]
	b	walk_token
walk_prop:
	ldr	x4, [sp, #16]
	ldr	x5, [sp, #88]
	add	x6, x4, #8
	cmp	x6, x5
	b.hi	walk_fail
	ldr	w2, [x4]
	rev	w2, w2
	ldr	w3, [x4, #4]
	rev	w3, w3
	add	x5, x4, #8
	add	x6, x5, x2
	add	x6, x6, #3
	bic	x6, x6, #3
	str	x6, [sp, #16]
	ldr	x7, [sp, #32]
	ldr	x8, [sp, #40]
	cmp	x7, x8
	b.ne	walk_token
	cmp	w2, #8
	b.ne	walk_token
	ldr	x0, [sp, #24]
	add	x0, x0, x3
	str	x5, [sp, #72]
	str	x0, [sp, #80]
	adr	x1, prop_start
	bl	streq
	cmp	w0, #0
	b.ne	walk_prop_end
	ldr	x5, [sp, #72]
	str	x5, [sp, #48]
walk_prop_end:
	ldr	x0, [sp, #80]
	adr	x1, prop_end
	bl	streq
	cmp	w0, #0
	b.ne	walk_token
	ldr	x5, [sp, #72]
	str	x5, [sp, #56]
	b	walk_token
walk_done:
	ldr	x0, [sp, #48]
	cbz	x0, walk_fail
	ldr	x1, [sp, #56]
	cbz	x1, walk_fail
	ldr	x2, [sp, #64]
	str	x1, [x2]
	ldp	x29, x30, [sp], #96
	ret
walk_fail:
	ldr	x2, [sp, #64]
	str	xzr, [x2]
	mov	x0, #0
	ldp	x29, x30, [sp], #96
	ret

/* x0 pointer, result in x0. */
load_be64:
	ldr	w1, [x0]
	ldr	w2, [x0, #4]
	rev	w1, w1
	rev	w2, w2
	orr	x0, x2, x1, lsl #32
	ret

/* x0 pointer, x1 value. */
store_be64:
	lsr	x2, x1, #32
	rev	w2, w2
	mov	w3, w1
	rev	w3, w3
	str	w2, [x0]
	str	w3, [x0, #4]
	ret

skip_name:
	ldrb	w1, [x0], #1
	cbnz	w1, skip_name
	add	x0, x0, #3
	bic	x0, x0, #3
	ret

streq:
	ldrb	w2, [x0], #1
	ldrb	w3, [x1], #1
	cmp	w2, w3
	b.ne	streq_no
	cbnz	w2, streq
	mov	w0, #0
	ret
streq_no:
	mov	w0, #1
	ret

.p2align 3
candidates:
	.quad	0x81000000
	.quad	0x82000000
	.quad	0x83000000
	.quad	0x84000000
	.quad	0x9b000000
	.quad	0xa0000000
	.quad	0xa2000000
	.quad	0xa9000000
	.quad	0xb1000000
	.quad	0
reserved:
	/* Stock no-map: hyp through CDSP, then splash, qsee, ramoops, CDSP sec. */
	.quad	0x85700000
	.quad	0x9a500000
	.quad	0x9c000000
	.quad	0x9f800000
	.quad	0xa1000000
	.quad	0xa2000000
	.quad	0xa4c00000
	.quad	0xa8800000
	.quad	0xaf000000
	.quad	0xb0400000
	.quad	0
	.quad	0
chosen_name:
	.asciz	"chosen"
prop_start:
	.asciz	"linux,initrd-start"
prop_end:
	.asciz	"linux,initrd-end"
.p2align 3
_end:
	nop
