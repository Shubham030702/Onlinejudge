from pydantic import BaseModel,Field


class EvaluationRequest(BaseModel):
    problem_id : int | str
    language : str
    code : str = Field(min_length=1,max_length=20000)

class ComplexityAnalysis(BaseModel):
    time : str
    space : str
    explanation : str = Field(min_length=1,max_length=20000)

class OptimizationAnalysis(BaseModel):
    available : bool
    approach : str
    time_complexity : str
    space_complexity : str
    explanation : str = Field(min_length=1,max_length=20000)

class EvaluationResponse(BaseModel):
    verdict : str
    message : str = Field(min_length=1,max_length=20000)
    complexity : ComplexityAnalysis
    optimization : OptimizationAnalysis
    score : int = Field(ge=0,le=100)
    
    