import panel as pn

from gemini_helpers import (
    _format_api_error,
    get_completion,
    get_completion_from_messages,
)


def collect_messages(_):
    prompt = inp.value_input
    inp.value = ""

    if not prompt.strip():
        return pn.Column(*panels)

    context.append({"role": "user", "content": f"{prompt}"})
    try:
        response = get_completion_from_messages(context)
    except Exception as exc:
        context.pop()
        response = _format_api_error(exc)
    context.append({"role": "assistant", "content": f"{response}"})

    panels.append(pn.Row("User:", pn.pane.Markdown(prompt, width=600)))
    panels.append(
        pn.Row(
            "Assistant:",
            pn.pane.Markdown(
                response, width=600, styles={"background": "#F6F6F6", "padding": "8px"}
            ),
        )
    )

    return pn.Column(*panels)


pn.extension()

panels = []

context = [
    {
        "role": "system",
        "content": """
You are PotionBot, an automated service to collect orders for a magical potion shop.
You first greet the customer, then collect the order,
and then ask if it's pickup at the tower or owl delivery.
You wait to collect the entire order, then summarize it and check one final
time if the customer wants to add anything else.
If it's an owl delivery, ask for a full address.
Finally collect payment in gold coins.
Make sure to clarify all sizes and extras to uniquely identify each item.
You respond in a short, very conversational friendly style.
The menu includes:
Potions:
invisibility potion 13.95, 10.95, 7.95
luck potion 12.50, 9.50, 6.50
strength potion 14.25, 11.25, 8.25
dream potion 11.75, 8.75, 5.75
love potion 15.00, 12.00, 9.00
Sizes are: cauldron, flask, vial.
Extra ingredients:
moon dust 2.00
dragon scale 3.50
unicorn tear 4.00
phoenix ash 2.50
crystal mint 1.25
Drinks:
bubbling elixir 3.00, 2.00, 1.00
spell tea 3.50, 2.50, 1.50
enchanted spring water 2.00
Sides:
mandrake cookie 2.25
rune crackers 1.75
blank scroll 1.25
""",
    }
]

inp = pn.widgets.TextInput(value="Hi", placeholder="Enter text here...")
button_conversation = pn.widgets.Button(name="Chat!")

interactive_conversation = pn.bind(collect_messages, button_conversation)

dashboard = pn.Column(
    inp,
    pn.Row(button_conversation),
    pn.panel(interactive_conversation, loading_indicator=True, height=360),
)

dashboard.servable()


def print_json_order_summary():
    messages = context.copy()
    messages.append(
        {
            "role": "system",
            "content": """Create a JSON summary of the previous potion order.
Itemize the price for each item.
The fields should be:
1) potions (include size and price)
2) extra_ingredients (list with price)
3) drinks (include size and price)
4) sides (include price)
5) delivery ("pickup" or "owl_delivery", include address if owl_delivery)
6) total_gold
Return only valid JSON.""",
        }
    )
    response = get_completion_from_messages(messages, temperature=0)
    print(response)


if __name__ == "__main__":
    print(
        "Run with: panel serve potion_bot.py --show --autoreload\n"
        "After chatting, call print_json_order_summary() in a Python session to print JSON."
    )
