def reverse_string(text):
    return text[::-1]


def count_vowels(text):
    vowels = "aeiouAEIOU"
    return sum(1 for ch in text if ch in vowels)


if __name__ == "__main__":
    print(reverse_string("hello world"))
    print(count_vowels("hello world"))
