from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.core.password_policy import check_new_password


class UserRegister(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(max_length=100)

    @model_validator(mode="after")
    def password_is_strong_enough(self):
        check_new_password(self.password, self.username)
        return self


class UserLogin(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=4, max_length=100)


class UserResponse(BaseModel):
    user_id: int
    username: str

    model_config = ConfigDict(from_attributes=True)
