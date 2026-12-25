
import logging
from datetime import datetime


logger = logging.getLogger(__name__)


class DateTimeTool:

    def get_current_datetime(self):

        now = datetime.now().astimezone()

        return {
            "date": now.strftime("%Y-%m-%d"),
            "time": now.strftime("%H:%M:%S"),
            "day": now.strftime("%A"),
            "timezone": str(now.tzinfo),
            "datetime": now.isoformat()
        }

    def get_current_date(self):

        return self.get_current_datetime()["date"]

    def get_current_time(self):

        return self.get_current_datetime()["time"]

    def get_current_day(self):

        return self.get_current_datetime()["day"]

    def get_formatted_datetime(self):

        now = datetime.now().astimezone()

        return now.strftime(
            "%A, %d %B %Y at %I:%M:%S %p %Z"
        )
