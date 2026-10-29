from pydantic import BaseModel
from typing import Optional, List, Union

class Input(BaseModel):
    prompt: str
    product_limit: int = 3
    
class EmbedInput(BaseModel):
    input: Optional[Union[str, List[str]]] = None
    inputs: Optional[Union[str, List[str]]] = None
    model: Optional[str] = None
    