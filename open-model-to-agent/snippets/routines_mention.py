# Condensed from foundry-samples #1234, agent/activity_routing.py
from microsoft_agents.activity import (
    Activity,
    ChannelAccount,
    ConversationAccount,
    Mention,
)


def mentions_agent(activity: Activity) -> bool:
    me = activity.recipient
    return me is not None and any(
        m.mentioned is not None and m.mentioned.id == me.id
        for m in activity.get_mentions()
    )


# region route
def routes_to_routines(activity: Activity) -> bool:
    if activity.type != "message":
        return False
    kind = activity.conversation.conversation_type
    if kind == "personal":
        return True
    shared = kind in ("groupChat", "channel")
    return shared and mentions_agent(activity)
# endregion route


def message(kind: str, mentioned: bool) -> Activity:
    bot = ChannelAccount(id="bot")
    tag = Mention(mentioned=bot, text="<at>Routines</at>")
    return Activity(
        type="message",
        channel_id="msteams",
        recipient=bot,
        conversation=ConversationAccount(id=kind, conversation_type=kind),
        entities=[tag] if mentioned else [],
    )


if __name__ == "__main__":
    for kind in ("personal", "groupChat", "channel"):
        for mentioned in (False, True):
            routed = routes_to_routines(message(kind, mentioned))
            how = "@Routines" if mentioned else "no mention"
            print(f"{kind:9} {how:10} -> {'routed' if routed else 'not routed'}")
