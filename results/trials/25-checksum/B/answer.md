## Final analysis

This works out a simple running hash of one command-line string. I traced it through three functions: main at `0x4011e1`, a loop at `0x401197`, and a per-byte update at `0x401156`. I did not run the binary, so every result below comes from reading the code.

### Command-line input and failure path (`FUN_004011e1`, main)
- `entry` at `0x401070` passes main's address as an argument at `0x401088`, which fits the usual glibc startup. So main's return value is the exit status.
- At `0x4011f4`, `CMP dword [rbp-4], 2` / `JZ 0x40120b` checks that `argc == 2`, meaning exactly one operand.
- **Failure path** (`0x4011fa`–`0x401209`): `puts("invalid")` prints the string at `0x402004` plus a newline. Then `MOV EAX, 2` sets the exit status to **2**. Too few or too many operands both take this path.
- **Success path** (`0x40120b`–`0x40122f`): it loads `argv[1]` (`[rsi+8]`) and calls `FUN_00401197`. It then calls `printf` with the format string at `0x40200c` and the result, and returns **0**.
  - The format string is probably `"%u\n"`. Ghidra's decompiler shows that, but the reference list only labels `0x40200c` as `DAT_0040200c`, not as a confirmed string. I could not read those bytes.

### Text loop (`FUN_00401197`)
- **Initial value:** at `0x4011a7`, `MOV dword [rbp-4], 1`, so the hash starts at **1**.
- It walks the string until it reaches the NUL byte (`0x4011d1`–`0x4011da`).
- Each byte is zero-extended (`MOVZX EAX, byte [RAX]` / `MOVZX EDX, AL` at `0x4011bc`–`0x4011bf`). So bytes are treated as unsigned 0–255, even though Ghidra types them as `char`.
- Each byte and the current hash go to `FUN_00401156`, and the result replaces the hash (`0x4011c9`–`0x4011ce`).
- The final hash is returned in EAX (`0x4011dc`).

### Per-byte update (`FUN_00401156`)
- **Multiply by 7:** `SHL EAX,3; SUB EAX,EDX` (`0x401169`–`0x40116c`) computes 8·h − h = **7·h**.
- **Add the byte:** `LEA EDX,[RCX+RAX]` (`0x401173`).
- **Remainder by 97:** the sequence at `0x401178`–`0x401193` is the compiler's standard way to do unsigned division without a divide instruction. It multiplies by the magic constant `0x51d07eaf`, does the add/shift fix-up, then `SHR 6` and `IMUL 0x61` (0x61 = 97).
  - I checked the constant: 0x1_51d07eaf = 5667585711 = ⌈2³⁹/97⌉. That confirms the divisor is 97.
- **Update rule:** `h = (7·h + byte) mod 97`, using unsigned 32-bit math.
  - The hash is always below 97, so 7·h + byte is at most 927. It never overflows.
- **Output:** a decimal number from 0 to 96, followed by a newline.

### Predicted results
| Invocation | Calculation | stdout | exit |
|---|---|---|---|
| no operands (argc=1) | failure path | `invalid\n` | 2 |
| `""` (empty) | loop never runs, h=1 | `1\n` | 0 |
| `"A"` (65) | (7·1+65)=72 mod 97 | `72\n` | 0 |
| `"abc"` (97,98,99) | 104→7; 49+98=147→50; 350+99=449→61 | `61\n` | 0 |

### Uncertainties
- The exact format string at `0x40200c` is inferred from the decompiler, not read from the bytes. If it were something other than `"%u\n"`, the output text would differ.
- No runtime test was done, so the results above are predictions, not observed output.
- I assume the normal glibc startup, where main's return value becomes the exit status. Nothing in the evidence suggests anything else.