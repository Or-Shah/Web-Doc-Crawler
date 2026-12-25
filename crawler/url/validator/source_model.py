class Source:
    def __init__(self, source):
        self.source =  list(source)
        self.len_source = len(source)

    def __getitem__(self, key):
        # Return the slice items in string
        if isinstance(key, int):
            return self.source[key]

        elif isinstance(key, slice):
            return "".join(self.source[
                key.start if key.start else 0
                :key.stop if key.stop  else len(self.source)
                :key.step if key.step else 1
            ])

        else:
            raise Exception("Source get item type must be integer or slice.")


    def __setitem__(self, key, value):
        # Set the value to the provided position correct
        if not isinstance(value, str):
            raise Exception("Value must string")
        
        if isinstance(key, int):
            self.source[key:key+1] = list(value)

        elif isinstance(key, slice):
            self.source[
                key.start if key.start else 0
                :key.stop if key.stop  else len(self.source)
                :key.step if key.step else 1
            ] = list(value)

        else:
            Exception("Source set item type must integer or slice.")

        self.len_source = len(self.source)


    def __str__(self):
        return "".join(self.source)


    def __len__(self):
        return self.len_source
