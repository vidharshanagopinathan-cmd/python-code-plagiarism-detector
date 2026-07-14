def factorial(n):
    if n == 0:
        return 1
    return n * factorial(n - 1)


def is_prime(number):
    if number < 2:
        return False
    for i in range(2, int(number ** 0.5) + 1):
        if number % i == 0:
            return False
    return True


if __name__ == "__main__":
    print(factorial(5))
    print(is_prime(17))
