/*
 * glint_tx.c - transmit path of the GLINT implant
 *
 * Case IR-2026-1120-03. Recovered from the flash of the status-lamp
 * controller on rack B2-07 (HSM room B2). Decompiled and cleaned up by the
 * IR team: names and comments are ours, the logic is the implant's.
 *
 * The timer reload value (the chip length) and the message buffer were in
 * an encrypted config block that we could not recover. They are not here.
 */
#include <stdint.h>
#include <stddef.h>
#include <string.h>

#define GLINT_MAXPAY 16

/* On air, in exactly this order, every byte MSB first. No padding.
 * 25 bytes = 200 bits = 400 chips per packet. */
struct glint_pkt {
    uint8_t pre[2];                 /* 0x55 0x55                              */
    uint8_t sync[2];                /* 0xD3 0x91                              */
    uint8_t seq;                    /* 0 .. total-1                           */
    uint8_t total;                  /* packets in one message                 */
    uint8_t len;                    /* payload bytes used, 1..16              */
    uint8_t payload[GLINT_MAXPAY];  /* unused bytes are 0x00                  */
    uint8_t crc[2];                 /* crc16(&seq, 19), high byte first       */
};

/* poly 0x1021, init 0xFFFF, no reflection, no final xor
 * (crc16("123456789", 9) == 0x29B1) */
static uint16_t crc16(const uint8_t *p, size_t n)
{
    uint16_t c = 0xFFFF;
    while (n--) {
        c ^= (uint16_t)(*p++) << 8;
        for (int i = 0; i < 8; i++)
            c = (c & 0x8000) ? (uint16_t)((c << 1) ^ 0x1021) : (uint16_t)(c << 1);
    }
    return c;
}

/* Board support (not shown): lamp_set() drives the rack status lamp,
 * 1 = lit. tim2_wait_update() blocks until the next TIM2 update event.
 * TIM2 is clocked from the MCU's internal RC oscillator (this board has
 * no crystal) and is left free-running, so one chip = one TIM2 period. */
extern void lamp_set(int on);
extern void tim2_wait_update(void);

static void chip(int on)
{
    lamp_set(on);
    tim2_wait_update();
}

/* Manchester: bit 1 -> lit, dark ; bit 0 -> dark, lit */
static void send_byte(uint8_t b)
{
    for (int i = 7; i >= 0; i--) {
        int v = (b >> i) & 1;
        chip(v);
        chip(!v);
    }
}

static void build(struct glint_pkt *pk, const uint8_t *msg, size_t n,
                  uint8_t seq, uint8_t total)
{
    size_t off = (size_t)seq * GLINT_MAXPAY;
    size_t len = n - off < GLINT_MAXPAY ? n - off : GLINT_MAXPAY;

    memset(pk, 0, sizeof *pk);
    pk->pre[0] = pk->pre[1] = 0x55;
    pk->sync[0] = 0xD3;
    pk->sync[1] = 0x91;
    pk->seq = seq;
    pk->total = total;
    pk->len = (uint8_t)len;
    memcpy(pk->payload, msg + off, len);
    uint16_t c = crc16(&pk->seq, 3 + GLINT_MAXPAY);
    pk->crc[0] = (uint8_t)(c >> 8);
    pk->crc[1] = (uint8_t)c;
}

/* Runs forever once armed: the whole message, packet after packet,
 * back to back with no idle time, then again from packet 0. */
void glint_tx_loop(const uint8_t *msg, size_t n)
{
    struct glint_pkt pk;
    uint8_t total = (uint8_t)((n + GLINT_MAXPAY - 1) / GLINT_MAXPAY);

    for (;;) {
        for (uint8_t s = 0; s < total; s++) {
            build(&pk, msg, n, s, total);
            const uint8_t *b = (const uint8_t *)&pk;
            for (size_t i = 0; i < sizeof pk; i++)
                send_byte(b[i]);
        }
    }
}
