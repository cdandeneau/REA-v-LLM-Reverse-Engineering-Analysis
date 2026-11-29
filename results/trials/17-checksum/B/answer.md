## Final analysis

**Summary:** The program takes exactly one argument and computes a small checksum of its bytes: start at 1, then for each byte do `h = (7*h + byte) mod 97`. It prints the result as an unsigned decimal followed by a newline and exits with status 0. With any other number of arguments it prints `invalid` and exits with status 2.

### Command-line input and failure path (`FUN_004011e1`, effectively `main`)
- `entry` (0x401070) passes `FUN_004011e1` as a parameter at 0x401088. That is the usual way the C runtime hands over `main`, which it then calls, so I treat this function as `main(argc, argv)`.
- At 0x4011f4, `CMP dword [RBP-4], 2` / `JZ 0x40120b`: the program needs **argc == 2**, meaning exactly one operand.
- **Failure path** (0x4011fa–0x401209): it calls `puts` with the string at 0x402004 (`"invalid"`), sets EAX = 2 and returns. The result is stdout `invalid\n` and **exit status 2**. This covers no operands and also two or more operands.
- **Success path** (0x40120b–0x40122f): it loads `argv[1]` (`[RSI+8]`), calls `FUN_00401197`, then calls `printf(0x40200c, result)` and returns 0.

### Text-processing helper (`FUN_00401197`)
- **Initial value:** `MOV dword [RBP-4], 1` at 0x4011a7, so the checksum starts at **1**.
- It walks through the string one byte at a time until it reaches the terminating NUL byte (0x4011d1–0x4011da). Each byte is zero-extended (`MOVZX` at 0x4011bc and 0x4011bf), so it is read as an unsigned value from 0 to 255. Each byte and the current value go to `FUN_00401156`, and the return value becomes the new checksum (0x4011c9–0x4011ce).
- The final value is returned in EAX (0x4011dc).

### Per-byte update (`FUN_00401156`)
- 0x401164–0x40116c: `EAX = (h<<3) - h`, which is **7·h**.
- 0x401173: adds the byte, giving `t = 7h + c`.
- 0x401178–0x401193: this sequence computes the remainder of `t` divided by 97 without a divide instruction. It multiplies by `0x51d07eaf`, keeps the high half, does a sub/shift-by-1/add fix-up, shifts right by 6, then computes `t − q·0x61`. 0x61 is **97**, and the decompiler's high p-code agrees (`INT_REM … 0x61`).
- **Update:** `h = (7*h + c) mod 97`, using unsigned 32-bit arithmetic. Because h is always below 97 and c is at most 255, `t` stays at or below 927, so overflow cannot happen. The result is always between 0 and 96.

### Output
`printf("%u\n", h)`, then exit status 0.

### Predictions
| Invocation | stdout | exit |
|---|---|---|
| no operands (argc=1) | `invalid` + newline | 2 |
| `""` (empty operand) | `1` + newline (loop never runs) | 0 |
| `"A"` (0x41 = 65) | 7·1+65 = 72, so `72` + newline | 0 |
| `"abc"` | 7+97=104→**7**; 49+98=147→**50**; 350+99=449→449−388=**61**, so `61` + newline | 0 |

### Uncertainties
- **Format string:** I didn't read the bytes at 0x40200c directly. Ghidra only labels it `DAT_0040200c`, and the `"%u\n"` text comes from the decompiler. Its placement in the 16-byte `.rodata` right after `"invalid\0"` supports it. If the format were different, the printed form could change, but not the computed values.
- **Exit status:** I'm assuming the startup code passes `main`'s return value to `exit`, as glibc normally does. I didn't inspect `entry` itself.
- **Buffered output:** If writing to stdout fails, the exit status is still 0 or 2, because the program never checks the return values of `printf` and `puts`.