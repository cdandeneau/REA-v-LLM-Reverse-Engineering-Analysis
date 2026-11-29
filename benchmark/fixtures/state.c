#include <stdio.h>

enum state { IDLE, ACTIVE, PAUSED };

static enum state step(enum state previous, char input)
{
    if (input == 'X')
        return IDLE;
    if (previous == IDLE && input == 'S')
        return ACTIVE;
    if (previous == ACTIVE && input == 'P')
        return PAUSED;
    if (previous == PAUSED && input == 'R')
        return ACTIVE;
    return previous;
}

static unsigned process(const char *text, enum state *state)
{
    unsigned changes = 0;
    *state = IDLE;
    while (*text) {
        enum state next = step(*state, *text++);
        changes += next != *state;
        *state = next;
    }
    return changes;
}

int main(int argc, char **argv)
{
    static const char *names[] = {"idle", "active", "paused"};
    enum state state;
    if (argc != 2) {
        puts("invalid");
        return 2;
    }
    unsigned changes = process(argv[1], &state);
    printf("%s %u\n", names[state], changes);
    return 0;
}
