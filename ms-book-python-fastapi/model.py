from datetime import date

from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


class Book(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, validate_by_name=True)

    id: int
    title: str
    isbn: str
    language_id: int
    num_pages: int
    publication_date: date
    publisher_id: int
