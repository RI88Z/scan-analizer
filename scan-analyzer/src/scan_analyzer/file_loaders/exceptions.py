class MultipleExtensionLoaders(Exception):
    def __init__(self, extension):
        super().__init__(f"Multiple loaders registered for extension: '{extension}'")

class FailedToLoadFile(Exception):
    def __init__(self, file_path, msg):
        super().__init__(f"Failed to load file from path '{file_path}: {msg}")

class UnhandledFileExtension(Exception):
    def __init__(self, ext):
        super().__init__(f"Extension {ext} is not supported")
