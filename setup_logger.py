import logging
from pathlib import Path
from config import settings
import logging.config
from logging.handlers import RotatingFileHandler



logging.config.dictConfig({
    'version': 1,
    'disable_existing_loggers': True,
})

Path(settings.log_file).parent.mkdir(exist_ok=True, parents=True)


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    handlers=[RotatingFileHandler(
            filename=settings.log_file,
            maxBytes=5 * 1024 * 1024,
            backupCount=3,
            encoding="utf-8",
        ),
    ]
)


logger = logging.getLogger(__name__)