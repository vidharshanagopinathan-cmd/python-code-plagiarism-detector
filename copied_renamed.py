def fact(x):
    if x == 0:
        return 1
    return x * fact(x - 1)


def check_prime(num):
    if num < 2:
        return False
    for idx in range(2, int(num ** 0.5) + 1):
        if num % idx == 0:
            return False
    return True


if __name__ == "__main__":
    print(fact(5))
    print(check_prime(17))
