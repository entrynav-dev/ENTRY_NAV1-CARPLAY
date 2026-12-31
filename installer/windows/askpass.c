/*
 * F31 CarPlay Installer - SSH_ASKPASS helper for Windows OpenSSH.
 * (C) 2026, project-local code. No external dependencies.
 *
 * Windows ssh.exe ignores SSH_ASKPASS on some Windows 11 builds unless
 * SSH_ASKPASS_REQUIRE=force is set. This small GUI-subsystem executable
 * writes the password from F31_SSH_PASSWORD to inherited stdout, so no
 * console window flashes and the password never appears on a command line.
 */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>

int WINAPI WinMain(HINSTANCE instance, HINSTANCE previous, LPSTR command, int show)
{
    char password[512];
    DWORD length;
    HANDLE output;
    DWORD written = 0;
    (void)instance; (void)previous; (void)command; (void)show;

    length = GetEnvironmentVariableA("F31_SSH_PASSWORD", password, (DWORD)sizeof(password));
    if (length == 0 || length >= sizeof(password)) {
        return 1;
    }
    output = GetStdHandle(STD_OUTPUT_HANDLE);
    if (output == NULL || output == INVALID_HANDLE_VALUE) {
        return 2;
    }
    if (!WriteFile(output, password, length, &written, NULL) || written != length) {
        return 3;
    }
    if (!WriteFile(output, "\r\n", 2, &written, NULL)) {
        return 4;
    }
    return 0;
}
