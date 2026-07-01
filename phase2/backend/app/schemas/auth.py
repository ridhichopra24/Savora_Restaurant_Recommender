from pydantic import BaseModel, EmailStr, ConfigDict, Field


class SignupIn(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(min_length=6)
    city: str | None = None


class LoginIn(BaseModel):
    email: EmailStr
    password: str


class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshIn(BaseModel):
    refresh_token: str


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    username: str
    email: str
    city: str | None = None
    profile_image: str | None = None
    preferred_cuisines: list[str] | None = None
    preferred_price_range: str | None = None
    dietary_preference: str | None = None
    spice_preference: str | None = None
    favorite_dishes: list[str] | None = None
    onboarded: int = 0


class OnboardingIn(BaseModel):
    preferred_cuisines: list[str] = []
    preferred_price_range: str | None = None
    dietary_preference: str | None = None
    spice_preference: str | None = None
    favorite_dishes: list[str] = []
    city: str | None = None
    latitude: float | None = None
    longitude: float | None = None


class ProfileUpdateIn(BaseModel):
    username: str | None = None
    city: str | None = None
    profile_image: str | None = None
    latitude: float | None = None
    longitude: float | None = None
