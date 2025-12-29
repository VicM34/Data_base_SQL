from dataclasses import dataclass
from typing import Any, Dict, Optional


@dataclass
class Employer:
    """Модель работодателя"""

    id: int
    name: str
    url: Optional[str] = None
    alternate_url: Optional[str] = None
    description: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> Optional['Employer']:
        """Создает экземпляр из словаря API"""
        if not data:
            return None

        employer_id = data.get('id')
        name = data.get('name')

        if employer_id is None or name is None:
            return None

        return cls(
            id=int(employer_id),
            name=str(name),
            url=data.get('site_url'),
            alternate_url=data.get('alternate_url'),
            description=data.get('description'),
        )


@dataclass
class Salary:
    """Модель зарплаты"""

    from_: Optional[int] = None
    to: Optional[int] = None
    currency: Optional[str] = None
    gross: Optional[bool] = None

    @classmethod
    def from_dict(cls, data: Optional[dict]) -> Optional['Salary']:
        """Создает экземпляр из словаря API"""
        if not data:
            return None
        return cls(from_=data.get('from'), to=data.get('to'), currency=data.get('currency'), gross=data.get('gross'))

    @property
    def average(self) -> Optional[int]:
        """Возвращает среднюю зарплату"""
        if self.from_ and self.to:
            return (self.from_ + self.to) // 2
        return self.from_ or self.to


@dataclass
class Vacancy:
    """Модель вакансии"""

    id: int
    name: str
    employer_id: int
    salary: Optional[Salary] = None
    url: Optional[str] = None
    alternate_url: Optional[str] = None
    snippet_requirement: Optional[str] = None
    snippet_responsibility: Optional[str] = None
    experience: Optional[str] = None
    employment: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> Optional['Vacancy']:
        """Создает экземпляр из словаря API"""
        if not data:
            return None

        vacancy_id = data.get('id')
        name = data.get('name')
        employer = data.get('employer', {})
        employer_id = employer.get('id') if isinstance(employer, dict) else None

        if vacancy_id is None or name is None or employer_id is None:
            return None

        return cls(
            id=int(vacancy_id),
            name=str(name),
            employer_id=int(employer_id),
            salary=Salary.from_dict(data.get('salary')),
            url=data.get('url'),
            alternate_url=data.get('alternate_url'),
            snippet_requirement=data.get('snippet', {}).get('requirement'),
            snippet_responsibility=data.get('snippet', {}).get('responsibility'),
            experience=data.get('experience', {}).get('name'),
            employment=data.get('employment', {}).get('name'),
        )
