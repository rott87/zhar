"""
Интернационализация (i18n) утилити за ЖАР.

Поддържа:
- gettext за превод на съобщения
- babel за форматиране на дати и числа
- Автоматично определяне на локала
- Fallback към английски при липса на превод
"""

import gettext
import locale
import os
from pathlib import Path
from typing import Optional

# Променлива за текущия gettext translation
_translation: Optional[gettext.NullTranslations] = None


def get_locale_dir() -> Path:
    """
    Връща пътя към директорията с локали.
    
    Returns:
        Path към locales/ директорията
    """
    # Намери локалата директория спрямо core/ модула
    core_dir = Path(__file__).parent
    project_root = core_dir.parent
    return project_root / "locales"


def get_system_locale() -> str:
    """
    Определя системната локала.
    
    Returns:
        Локаль в формат 'bg_BG' или 'en_US' (fallback)
    """
    try:
        # Опитвай се да вземеш локалата от системните настройки
        sys_locale, _ = locale.getlocale()
        if sys_locale:
            # Конвертирай в формат 'bg_BG'
            if 'bg' in sys_locale.lower() or 'bulgarian' in sys_locale.lower():
                return 'bg_BG'
            elif 'en' in sys_locale.lower() or 'english' in sys_locale.lower():
                return 'en_US'
    except (ValueError, AttributeError):
        pass
    
    # Проверка на LANG/LC_ALL променливите
    lang = os.environ.get('LANG', '') or os.environ.get('LC_ALL', '')
    if lang:
        if 'bg' in lang.lower():
            return 'bg_BG'
        elif 'en' in lang.lower():
            return 'en_US'
    
    # Fallback към български (по подразбиране за ЖАР)
    return 'bg_BG'


def setup_i18n(locale_name: Optional[str] = None, domain: str = 'zhar') -> gettext.NullTranslations:
    """
    Настройва i18n системата за превод на съобщения.
    
    Args:
        locale_name: Име на локалата (например 'bg_BG', 'en_US'). Ако е None, използва системната локала.
        domain: Име на gettext домейна (по подразбиране: 'zhar')
        
    Returns:
        gettext translation обект
    """
    global _translation
    
    if locale_name is None:
        locale_name = get_system_locale()
    
    locale_dir = get_locale_dir()
    
    try:
        # Опитвай се да заредиш превода
        _translation = gettext.translation(
            domain=domain,
            localedir=str(locale_dir),
            languages=[locale_name],
            fallback=True  # Fallback към оригиналния текст ако преводът не е наличен
        )
        # Активирай превода
        _translation.install()
    except (OSError, IOError) as e:
        # Ако има проблем, използвай NullTranslations (няма превод)
        _translation = gettext.NullTranslations()
        # Но все пак активирай за да работи _() функцията
        _translation.install()
    
    return _translation


def get_translation() -> gettext.NullTranslations:
    """
    Връща текущия translation обект.
    
    Returns:
        gettext translation обект
    """
    global _translation
    if _translation is None:
        setup_i18n()
    return _translation


def _(message: str) -> str:
    """
    Превежда съобщение (gettext alias).
    
    Args:
        message: Съобщение за превод
        
    Returns:
        Преведено съобщение или оригиналното ако няма превод
    """
    translation = get_translation()
    return translation.gettext(message)


def _n(singular: str, plural: str, count: int) -> str:
    """
    Превежда съобщение в единствено/множествено число (gettext ngettext).
    
    Args:
        singular: Съобщение в единствено число
        plural: Съобщение в множествено число
        count: Брой (използва се за определяне на формата)
        
    Returns:
        Преведено съобщение в правилната форма
    """
    translation = get_translation()
    return translation.ngettext(singular, plural, count)


def format_number(number: float, locale_name: Optional[str] = None) -> str:
    """
    Форматира число според локалата.
    
    Args:
        number: Число за форматиране
        locale_name: Име на локалата (по подразбиране: системната локала)
        
    Returns:
        Форматирано число като низ
    """
    if locale_name is None:
        locale_name = get_system_locale()
    
    try:
        from babel.numbers import format_number as babel_format_number
        return babel_format_number(number, locale=locale_name)
    except ImportError:
        # Fallback ако babel не е инсталиран
        return str(number)
    except Exception:
        # Fallback при грешка
        return str(number)


def format_decimal(number: float, locale_name: Optional[str] = None, format: Optional[str] = None) -> str:
    """
    Форматира десетично число според локалата.
    
    Args:
        number: Десетично число
        locale_name: Име на локалата (по подразбиране: системната локала)
        format: Формат за форматиране (например '#,##0.00')
        
    Returns:
        Форматирано число като низ
    """
    if locale_name is None:
        locale_name = get_system_locale()
    
    try:
        from babel.numbers import format_decimal as babel_format_decimal
        return babel_format_decimal(number, locale=locale_name, format=format)
    except ImportError:
        # Fallback ако babel не е инсталиран
        return str(number)
    except Exception:
        # Fallback при грешка
        return str(number)


def format_currency(amount: float, currency: str = 'BGN', locale_name: Optional[str] = None) -> str:
    """
    Форматира парична сума според локалата.
    
    Args:
        amount: Сума
        currency: Валута (по подразбиране: 'BGN')
        locale_name: Име на локалата (по подразбиране: системната локала)
        
    Returns:
        Форматирана парична сума като низ
    """
    if locale_name is None:
        locale_name = get_system_locale()
    
    try:
        from babel.numbers import format_currency as babel_format_currency
        return babel_format_currency(amount, currency, locale=locale_name)
    except ImportError:
        # Fallback ако babel не е инсталиран
        return f"{amount} {currency}"
    except Exception:
        # Fallback при грешка
        return f"{amount} {currency}"


def format_date(date, locale_name: Optional[str] = None, format: str = 'short') -> str:
    """
    Форматира дата според локалата.
    
    Args:
        date: Дата (datetime обект)
        locale_name: Име на локалата (по подразбиране: системната локала)
        format: Формат ('short', 'medium', 'long', 'full' или custom format)
        
    Returns:
        Форматирана дата като низ
    """
    if locale_name is None:
        locale_name = get_system_locale()
    
    try:
        from babel.dates import format_date as babel_format_date
        return babel_format_date(date, locale=locale_name, format=format)
    except ImportError:
        # Fallback ако babel не е инсталиран
        return date.strftime('%Y-%m-%d')
    except Exception:
        # Fallback при грешка
        return str(date)


def format_datetime(dt, locale_name: Optional[str] = None, format: str = 'short') -> str:
    """
    Форматира дата и време според локалата.
    
    Args:
        dt: Дата и време (datetime обект)
        locale_name: Име на локалата (по подразбиране: системната локала)
        format: Формат ('short', 'medium', 'long', 'full' или custom format)
        
    Returns:
        Форматирана дата и време като низ
    """
    if locale_name is None:
        locale_name = get_system_locale()
    
    try:
        from babel.dates import format_datetime as babel_format_datetime
        return babel_format_datetime(dt, locale=locale_name, format=format)
    except ImportError:
        # Fallback ако babel не е инсталиран
        return dt.strftime('%Y-%m-%d %H:%M:%S')
    except Exception:
        # Fallback при грешка
        return str(dt)


def format_time(time, locale_name: Optional[str] = None, format: str = 'short') -> str:
    """
    Форматира време според локалата.
    
    Args:
        time: Време (time или datetime обект)
        locale_name: Име на локалата (по подразбиране: системната локала)
        format: Формат ('short', 'medium', 'long', 'full' или custom format)
        
    Returns:
        Форматирано време като низ
    """
    if locale_name is None:
        locale_name = get_system_locale()
    
    try:
        from babel.dates import format_time as babel_format_time
        return babel_format_time(time, locale=locale_name, format=format)
    except ImportError:
        # Fallback ако babel не е инсталиран
        return time.strftime('%H:%M:%S')
    except Exception:
        # Fallback при грешка
        return str(time)


# Инициализация при импортиране на модула
# Може да се деактивира ако искаш ръчно контролиране
try:
    setup_i18n()
except Exception:
    # Fallback ако има проблем с инициализацията
    pass

