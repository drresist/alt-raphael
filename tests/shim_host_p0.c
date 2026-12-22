/* SPDX-License-Identifier: MIT */
/* Adapted from omaxiaomi9t tests/shim_host.c (commit 50224135…).  The
 * stage-6 RAM shim puts the DTB at +0x900000; the stage-8 full P0 shim
 * uses +0x2300000 and a 0x2500000-byte staging window. */
/* User-mode test on ARM64. The destination is process memory, never DRAM MMIO. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int stage(const void *fdt, unsigned long self0, unsigned long self1,
	  unsigned long *kernel_out, unsigned long *dtb_out,
	  unsigned long dest_override);
#ifndef RAPHAEL_SCREEN
int plant_marks(void *kernel);
#endif
unsigned long choose_base(unsigned long self0, unsigned long self1,
			  unsigned long ram0, unsigned long ram1);
void *walk(const void *fdt, void **end_out);

static void fail(const char *what)
{
	fprintf(stderr, "shim host: %s\n", what);
	exit(1);
}

static void store_be64(void *ptr, uint64_t value)
{
	unsigned char *out = ptr;

	for (int i = 7; i >= 0; i--)
		out[7 - i] = (unsigned char)(value >> (i * 8));
}

static uint64_t load_be64(const void *ptr)
{
	const unsigned char *in = ptr;
	uint64_t value = 0;

	for (int i = 0; i < 8; i++)
		value = (value << 8) | in[i];
	return value;
}

static uint32_t load_le32(const unsigned char *p)
{
	return (uint32_t)p[0] | ((uint32_t)p[1] << 8) |
	       ((uint32_t)p[2] << 16) | ((uint32_t)p[3] << 24);
}

static void expect_base(unsigned long self0, unsigned long self1,
			unsigned long ram0, unsigned long ram1,
			unsigned long want)
{
	unsigned long got = choose_base(self0, self1, ram0, ram1);

	if (got != want) {
		fprintf(stderr, "choose_base %lx %lx %lx %lx -> %lx want %lx\n",
			self0, self1, ram0, ram1, got, want);
		exit(1);
	}
}

int main(int argc, char **argv)
{
	FILE *fp;
	long fdt_len, ram_len;
	unsigned char *fdt, *ram, *dest;
	void *end = NULL;
	void *start;
	unsigned long kernel = 1, dtb = 1;
	unsigned koff, klen, doff, dlen, coff;
	const unsigned long window =
#ifdef RAPHAEL_P0
		0x2500000;
	const unsigned long dtb_offset = 0x2300000;
#else
		0xa00000;
	const unsigned long dtb_offset = 0x900000;
#endif

	if (argc != 8)
		fail("usage");
	koff = strtoul(argv[3], NULL, 10);
	klen = strtoul(argv[4], NULL, 10);
	doff = strtoul(argv[5], NULL, 10);
	dlen = strtoul(argv[6], NULL, 10);
	coff = strtoul(argv[7], NULL, 10);
	fp = fopen(argv[1], "rb");
	if (!fp)
		fail("fdt open");
	if (fseek(fp, 0, SEEK_END))
		fail("fdt seek");
	fdt_len = ftell(fp);
	if (fdt_len < 40 || fdt_len > 0x200000)
		fail("fdt size");
	rewind(fp);
	fdt = malloc(fdt_len);
	if (!fdt || fread(fdt, 1, fdt_len, fp) != (size_t)fdt_len)
		fail("fdt read");
	fclose(fp);
	fp = fopen(argv[2], "rb");
	if (!fp)
		fail("ram open");
	if (fseek(fp, 0, SEEK_END))
		fail("ram seek");
	ram_len = ftell(fp);
	if (ram_len < 32 || ram_len > 0x8000000 ||
	    (uint64_t)koff + klen > (uint64_t)ram_len ||
	    (uint64_t)doff + dlen > (uint64_t)ram_len || coff >= (uint64_t)ram_len)
		fail("ram size");
	rewind(fp);
	ram = malloc(ram_len);
	if (!ram || fread(ram, 1, ram_len, fp) != (size_t)ram_len)
		fail("ram read");
	fclose(fp);
#ifdef RAPHAEL_P0
	expect_base(0, 0, 0, 0, 0x81000000UL);
	expect_base(0, 0, 0x81000000UL, 0x81a00000UL, 0x82000000UL);
	expect_base(0x81000000UL, 0x84a00000UL, 0x9b000000UL, 0x9ba00000UL, 0xa2000000UL);
	expect_base(0x81a00000UL, 0x81a00001UL, 0, 0, 0x82000000UL);
	expect_base(0, ~0UL, 0, 0, 0);
	expect_base(0x80008000UL, 0x80010000UL, 0x8059f670UL, 0x85700000UL,
		    0xa2000000UL);
#else
	expect_base(0, 0, 0, 0, 0x81000000UL);
	expect_base(0, 0, 0x81000000UL, 0x81a00000UL, 0x82000000UL);
	expect_base(0x81000000UL, 0x84a00000UL, 0x9b000000UL, 0x9ba00000UL, 0xa0000000UL);
	expect_base(0x81a00000UL, 0x81a00001UL, 0, 0, 0x81000000UL);
	expect_base(0, ~0UL, 0, 0, 0);
#endif

	start = walk(fdt, &end);
	if (!start || !end)
		fail("walk");
	store_be64(start, (uint64_t)ram);
	store_be64(end, (uint64_t)ram + (uint64_t)ram_len);
	dest = calloc(1, window);
	if (!dest)
		fail("dest");
	if (stage(fdt, 0, 0, &kernel, &dtb, (unsigned long)dest) != 0)
		fail("stage");
	if (kernel != (unsigned long)dest || dtb != (unsigned long)dest + dtb_offset)
		fail("stage addresses");
	if (memcmp((void *)kernel, ram + koff, klen) != 0)
		fail("kernel bytes");
	start = walk((void *)dtb, &end);
	if (!start || !end)
		fail("staged walk");
	{
		uint32_t csize = load_le32(ram + 12);

		if (load_be64(start) != (uint64_t)(ram + coff))
			fail("initrd start");
		if (load_be64(end) != (uint64_t)(ram + coff) + csize)
			fail("initrd end");
		store_be64(start, 0);
		store_be64(end, 0);
	}
	if (memcmp((void *)dtb, ram + doff, dlen) != 0)
		fail("dtb bytes");

	start = walk(fdt, &end);
	if (!start || !end)
		fail("source walk");
	store_be64(end, (uint64_t)ram + (uint64_t)ram_len + 0x1000);
	if (stage(fdt, 0, 0, &kernel, &dtb, (unsigned long)dest) != 0)
		fail("padded initrd");
	store_be64(end, (uint64_t)ram + (uint64_t)ram_len + 0x20000);
	if (stage(fdt, 0, 0, &kernel, &dtb, (unsigned long)dest) == 0)
		fail("huge initrd was accepted");
	store_be64(end, (uint64_t)ram + (uint64_t)ram_len);

	kernel = dtb = 1;
	if (stage(fdt, 0, ~0UL, &kernel, &dtb, 0) == 0)
		fail("bad range was accepted");
	ram[0] ^= 1;
	if (stage(fdt, 0, 0, &kernel, &dtb, (unsigned long)dest) == 0)
		fail("bad magic was accepted");
#if !defined(RAPHAEL_SCREEN) && !defined(RAPHAEL_P0)
	{
		unsigned char *image = malloc(klen);
		unsigned char *bad = malloc(klen);
		static const unsigned sites[] = {0x3e5088, 0x3e50e4, 0x3e5618};
		static const unsigned targets[] = {0x100, 0x200, 0x300};
		int i;

		if (!image || !bad || klen < 0x3e5620)
			fail("plant buffer");
		memcpy(image, ram + koff, klen);
		if (plant_marks(image) != 0)
			fail("plant");
		for (i = 0; i < 3; i++) {
			uint32_t w = load_le32(image + sites[i]);
			int32_t imm = (int32_t)(w & 0x03ffffff);

			if ((w >> 26) != 5)
				fail("milestone is not B");
			if (imm & 0x02000000)
				imm -= 0x04000000;
			if ((unsigned long)sites[i] + (long)imm * 4 != targets[i])
				fail("milestone target");
		}
		if (load_le32(image + 0x100) != 0x10000010U)
			fail("enter stub");
		if (load_le32(image + 0x15c) != 0xd28a1191U)
			fail("enter return");
		if (load_le32(image + 0x168) != 0xd28faf91U)
			fail("enter target");
		if (load_le32(image + 0x25c) != 0xd28a1d11U)
			fail("el return");
		if (load_le32(image + 0x35c) != 0xd28ac391U)
			fail("mmu return");
		if (load_le32(image + 0x3e508c) != 0x94004b51U)
			fail("primary continuation");
		for (i = 0; i < 3; i++) {
			memcpy(bad, ram + koff, klen);
			bad[sites[i]] ^= 1;
			if (plant_marks(bad) == 0)
				fail("plant accepted a different kernel");
			bad[sites[i]] ^= 1;
			if (memcmp(bad, ram + koff, klen) != 0)
				fail("plant wrote despite a mismatch");
		}
		free(image);
		free(bad);
	}
	puts("SHIM PASS: FDT, kernel, DTB, initrd, marks and invalid inputs");
#else
	puts("SHIM PASS: FDT, kernel, DTB, initrd and invalid inputs (screen)");
#endif
	return 0;
}
