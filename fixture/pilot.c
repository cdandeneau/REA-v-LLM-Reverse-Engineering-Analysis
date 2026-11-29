#include <stdio.h>

static int normalize(int value)
{
    if (value < 0) return 0;
    if (value > 20) return 20;
    return value;
}

static int score(int value)
{
    int bounded = normalize(value);
    return bounded * 3 + (bounded % 2 ? 5 : 0);
}

static const char *band(int points)
{
    if (points >= 45) return "high";
    if (points >= 20) return "middle";
    return "low";
}

int main(void)
{
    int value;
    if (scanf("%d", &value) != 1) {
        puts("invalid");
        return 2;
    }
    int points = score(value);
    printf("%d %s\n", points, band(points));
    return 0;
}
