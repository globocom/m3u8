from m3u8 import protocol
from m3u8.version_matching_rules import VersionMatchingError, available_rules


def get_version(file_lines: list[str]):
    for line in file_lines:
        if line.startswith(protocol.ext_x_version):
            version = line.split(":")[1]
            return float(version)

    return None

def validate_multiple_version_decl(file_lines: list[str]):
    version_number_line_ctr = 0
    errors = []

    for number, line in enumerate(file_lines):
        if line.startswith(protocol.ext_x_version):
            version_number_line_ctr = version_number_line_ctr + 1

        if version_number_line_ctr > 1:
            errors.append(VersionMatchingError(
                line_number=number,
                line=line,
                description="There are multiple version declarations in the file.",
                how_to_fix="Remove all extra version declarations."
            ))
    return errors

def valid_in_all_rules(
    line_number: int, line: str, version: float
) -> list[VersionMatchingError]:
    errors = []
    for rule in available_rules:
        validator = rule(version, line_number, line)

        if not validator.validate():
            errors.append(validator.get_error())

    return errors


def validate(file_lines: list[str]) -> list[VersionMatchingError]:
    found_version = get_version(file_lines)
    if found_version is None:
        return []

    errors = []

    for number, line in enumerate(file_lines):
        errors_in_line = valid_in_all_rules(number, line, found_version)
        errors.extend(errors_in_line)

    errors.extend(validate_multiple_version_decl(file_lines))

    return errors
