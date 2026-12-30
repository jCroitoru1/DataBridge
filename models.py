from dataclasses import dataclasses 
@dataclass(frozen=True)
class TableReference:
    name:str
    schema:str|None=None
    catalog:str|None=None
@dataclass(frozen=True)
class ColumnMetaData:
    name:str
    data_type:str
    nullable:boolean | None=None
    ordinal_postion:int|None=None
    precision:int|None=None
    scale:int|None=None
    