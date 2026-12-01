class Source:
    def __init__(self, id, content):
        self.id = id
        self.content = content
        self.fields = self.parse_content(content)
    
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