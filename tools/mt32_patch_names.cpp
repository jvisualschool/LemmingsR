// Query the user's local ROM through Munt, without embedding any ROM data.
#define MT32EMU_API_TYPE 1
#include <mt32emu/mt32emu.h>
#include <cstdio>

int main(int argc, char **argv) {
    if (argc != 3) return 2;
    mt32emu_report_handler_i handler = {};
    auto context = mt32emu_create_context(handler, nullptr);
    if (mt32emu_add_rom_file(context, argv[1]) < 0 ||
        mt32emu_add_rom_file(context, argv[2]) < 0 || mt32emu_open_synth(context) < 0) return 1;
    for (int program = 0; program < 128; ++program) {
        mt32emu_play_msg_now(context, 0xC1 | (program << 8));
        std::printf("%d\t%s\n", program, mt32emu_get_patch_name(context, 0));
    }
    mt32emu_free_context(context);
}
