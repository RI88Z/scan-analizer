from .exceptions import MultipleExtensionLoaders

class LoadersRegister:
    _register = {}

    @classmethod
    def get_loader(cls, extension):
        loader = cls._register.get(extension)
        return loader
    
    @classmethod
    def register(cls, extensions):
        if isinstance(extensions, str):
            extensions = [extensions]
        elif not isinstance(extensions, list):
            raise TypeError("Extension need to be single string or list of strings")
        
        if len(extensions) == 0:
            raise ValueError("Need to specify minimum one extension")
        
        def wrapper(loader_class):
            for ext in extensions:
                if ext in cls._register.keys():
                    raise MultipleExtensionLoaders(ext)
                cls._register[ext] = loader_class
            return loader_class
        return wrapper