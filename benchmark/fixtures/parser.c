#include <stdio.h>

static const char *number(const char *text, unsigned *value)
{
    unsigned digits = 0;
    *value = 0;
    while (*text >= '0' && *text <= '9' && digits < 3) {
        *value = *value * 10 + (unsigned)(*text++ - '0');
        digits++;
    }
    return digits ? text : NULL;
}

static int pair(const char *text, unsigned *result)
{
    unsigned left, right;
    const char *end = number(text, &left);
    if (!end || *end != ':')
        return 0;
    end = number(end + 1, &right);
    if (!end || *end)
        return 0;
    *result = left * 2 + right;
    return 1;
}

int main(int argc, char **argv)
{
    unsigned result;
    if (argc != 2 || !pair(argv[1], &result)) {
        puts("invalid");
        return 2;
    }
    printf("%u\n", result);
    return 0;
}
