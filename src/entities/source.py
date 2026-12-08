class Source:
    FIELD_LABELS = {
        "reference_type": "Type",
        "citation_key": "Citation key",
        "title": "Title",
        "author": "Author",
        "year": "Year",
        "publisher": "Publisher",
        "isbn": "ISBN",
        "journal": "Journal",
        "volume": "Volume",
        "number": "Number",
        "pages": "Pages",
        "doi": "DOI",
        "url": "URL",
    }

    def __init__(self, id, values, custom_fields=()):
        self.id = id
        self.reference_type = values["reference_type"]
        self.citation_key = values["citation_key"]
        self.title = values["title"]
        self.author = values["author"]
        self.year = values["year"]
        self.publisher = values["publisher"]
        self.isbn = values["isbn"]
        self.journal = values["journal"]
        self.volume = values["volume"]
        self.number = values["number"]
        self.pages = values["pages"]
        self.doi = values["doi"]
        self.url = values["url"]
        self.custom_fields = list(custom_fields)
        self.fields = [
            (self.FIELD_LABELS[name], str(value))
            for name, value in values.items()
            if value is not None and value != ""
        ] + [(name, value) for name, value in self.custom_fields]
        self.content = self.format_content(self.fields)
    
    @staticmethod
    def parse_content(content: str) -> list[tuple[str, str]]:
        return [
            (name.strip(), value.strip())
            for line in content.splitlines()
            if ":" in line
            for name, value in [line.split(":", 1)]
        ]
    
    @staticmethod
    def format_content(source: list[tuple[str, str]]) -> str:
        return "".join(f"{name}: {value}\n" for name, value in source)

    def __str__(self):
        return f"{self.content}"