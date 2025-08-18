from typing import List

class Sanctions:
    def __init__(self):
        self.sanctions : List[SanctionInfo] = []

    def load_sanctions(self, sanctions):
        for details in sanctions:
            sanction = SanctionInfo(**details)
            self.sanctions.append(sanction)
        print(self.get_sanctioned_entity_names())

    def get_sanctioned_entity_names(self):
        entities = [sanction.name for sanction in self.sanctions if sanction.limit_enabled]
        return entities

class SanctionInfo:
    def __init__(self, name, limit_enabled, hourly_limit, daily_limit):
        self.set_name(name)
        self.set_limitation_enabled(limit_enabled)
        self.set_hourly_limit(hourly_limit)
        self.set_daily_limit(daily_limit)

    def set_name(self, name):
        self.name = name
        return self

    def set_limitation_enabled(self, limit_enabled):
        self.limit_enabled = limit_enabled
        return self

    def set_hourly_limit(self, hourly_limit):
        if(hourly_limit > 3600 or hourly_limit < 0):
            self.hourly_limit = 3600
        else:
            self.hourly_limit = hourly_limit
        return self

    def set_daily_limit(self, daily_limit):
        if(daily_limit > 36000 or daily_limit < 0):
            self.daily_limit = 36000
        else:
            self.daily_limit = daily_limit
        return self
    
    @staticmethod
    def get_saction_info_instance():
        return SanctionInfo()

    