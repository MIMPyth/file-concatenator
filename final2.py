"""Core classes for the file concatenator: file handling, colours and merging."""

import os


def log_execution(func):
    """Decorator that prints the name of the function before running it."""

    def wrapper(*args, **kwargs):
        print(f"Executing {func.__name__}...")
        return func(*args, **kwargs)

    return wrapper


class BaseFileHandler:
    """Base class holding a file name and an ANSI colour for terminal output."""

    def __init__(self, filename, color="white"):
        self.filename = filename
        self.color = self.validate_color(color)

    def __str__(self):
        return f"BaseFileHandler for {self.filename}"

    def __len__(self):
        return os.path.getsize(self.filename) if os.path.exists(self.filename) else 0

    @staticmethod
    def validate_color(color):
        """Return the ANSI escape code for a colour name (white if unknown)."""
        colors = {
            "red": "\033[31m",
            "green": "\033[32m",
            "yellow": "\033[33m",
            "blue": "\033[34m",
            "magenta": "\033[35m",
            "cyan": "\033[36m",
            "white": "\033[37m",
            "reset": "\033[0m",
        }
        return colors.get(color.lower(), colors["white"])


class FileConcatenator(BaseFileHandler):
    """Concatenates several text files into one output file."""

    def __init__(self, filename, color="white"):
        super().__init__(filename, color)
        self.content = ""

    @classmethod
    def from_file_list(cls, output_file, file_list, color="white"):
        """Create a concatenator and immediately merge the given files."""
        instance = cls(output_file, color)
        instance.concatenate_files(file_list)
        return instance

    @log_execution
    def concatenate_files(self, file_list):
        """Write every existing file in file_list into the output file."""
        with open(self.filename, "w", encoding="utf-8") as outfile:
            for file in file_list:
                if os.path.exists(file):
                    with open(file, "r", encoding="utf-8") as infile:
                        data = infile.read()
                        outfile.write(data + "\n")
            self.content = f"Concatenated {len(file_list)} files into {self.filename}"

    def file_line_generator(self):
        """Yield each line of the output file, wrapped in the chosen colour."""
        with open(self.filename, "r", encoding="utf-8") as f:
            for line in f:
                yield f"{self.color}{line.strip()}\033[0m"

    def __add__(self, other):
        if isinstance(other, FileConcatenator):
            new_filename = f"merged_{self.filename}_{other.filename}.txt"
            new_files = [self.filename, other.filename]
            return FileConcatenator.from_file_list(new_filename, new_files, self.color)
        raise TypeError("it cant be done")
