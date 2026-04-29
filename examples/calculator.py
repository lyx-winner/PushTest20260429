"""
Example module for demonstrating test generation
"""


class Calculator:
    """A simple calculator class for basic arithmetic operations."""

    def __init__(self):
        self.history = []

    def add(self, a: int, b: int) -> int:
        """Add two integers.

        Args:
            a: First integer
            b: Second integer

        Returns:
            Sum of a and b
        """
        result = a + b
        self.history.append(f"{a} + {b} = {result}")
        return result

    def subtract(self, a: int, b: int) -> int:
        """Subtract second integer from first.

        Args:
            a: First integer
            b: Second integer to subtract

        Returns:
            Difference of a and b
        """
        result = a - b
        self.history.append(f"{a} - {b} = {result}")
        return result

    def multiply(self, a: int, b: int) -> int:
        """Multiply two integers.

        Args:
            a: First integer
            b: Second integer

        Returns:
            Product of a and b
        """
        result = a * b
        self.history.append(f"{a} * {b} = {result}")
        return result

    def divide(self, a: float, b: float) -> float:
        """Divide first number by second.

        Args:
            a: Dividend
            b: Divisor

        Returns:
            Quotient of a divided by b

        Raises:
            ValueError: When b is zero
        """
        if b == 0:
            raise ValueError("Cannot divide by zero")
        result = a / b
        self.history.append(f"{a} / {b} = {result}")
        return result

    def get_history(self) -> list[str]:
        """Get calculation history.

        Returns:
            List of calculation records
        """
        return self.history.copy()

    def clear_history(self) -> None:
        """Clear calculation history."""
        self.history.clear()


def calculate_average(numbers: list[float]) -> float:
    """Calculate average of a list of numbers.

    Args:
        numbers: List of numbers

    Returns:
        Average value

    Raises:
        ValueError: When list is empty
    """
    if not numbers:
        raise ValueError("Cannot calculate average of empty list")
    return sum(numbers) / len(numbers)


def find_max_min(numbers: list[int]) -> tuple[int, int]:
    """Find maximum and minimum values in a list.

    Args:
        numbers: List of integers

    Returns:
        Tuple of (max, min)

    Raises:
        ValueError: When list is empty
    """
    if not numbers:
        raise ValueError("Cannot find max/min of empty list")
    return max(numbers), min(numbers)


def is_palindrome(text: str) -> bool:
    """Check if a string is a palindrome.

    Args:
        text: String to check

    Returns:
        True if palindrome, False otherwise
    """
    cleaned = text.lower().replace(" ", "")
    return cleaned == cleaned[::-1]


class StringUtils:
    """Utility class for string operations."""

    @staticmethod
    def reverse_string(text: str) -> str:
        """Reverse a string.

        Args:
            text: String to reverse

        Returns:
            Reversed string
        """
        return text[::-1]

    @staticmethod
    def count_words(text: str) -> int:
        """Count words in a string.

        Args:
            text: String to count words in

        Returns:
            Number of words
        """
        if not text.strip():
            return 0
        return len(text.strip().split())

    @staticmethod
    def capitalize_words(text: str) -> str:
        """Capitalize each word in a string.

        Args:
            text: String to capitalize

        Returns:
            String with each word capitalized
        """
        return " ".join(word.capitalize() for word in text.split())