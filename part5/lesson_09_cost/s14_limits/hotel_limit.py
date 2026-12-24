"""One limit for a whole hotel, behind the limit of the guest."""

from limit import DailyLimit

CALL_US = "The chat is closed for today. Please call the front desk."


class HotelLimit(DailyLimit):
    """The same counter, but all guests of a hotel share a row."""

    def __init__(self, limit=100.0, take=1.0, file=":memory:"):
        super().__init__(limit, take, file)
        self.name = "hotel_limit"  # ADK wants two different names

    def who(self, context):
        day = self.today().isoformat()
        return {"day": day, "guest": context.state["hotel"]}

    async def before_model_callback(self, **given):
        no = await super().before_model_callback(**given)
        if no:  # this guest did nothing wrong
            no.content.parts[0].text = CALL_US
        return no
