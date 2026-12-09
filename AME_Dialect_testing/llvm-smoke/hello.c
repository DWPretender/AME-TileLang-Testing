volatile unsigned int result;

int main(void) {
    result = 42;
    return result == 42 ? 0 : 1;
}
