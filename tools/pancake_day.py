"""Pancake Day page (/pancake-day): copy, sources and gift ideas.

No date is typed in here. tools/occasions.py adds the date rules and puts this in OCCASIONS, and
build_occasion() in tools/build.py fills the {placeholders} from the calculated dates.
Gift tuples are (label, shop, search term), the same as anniversaries.py.
"""

PANCAKE_DAY = {
    "key": "pancake-day",
    "name": "Pancake Day",
    "short": "Pancake Day",
    "minor": True,  # never takes the main nav place of a bigger gift occasion
    "added": "2027-01-01",
    "blurb": "Shrove Tuesday and Ash Wednesday for the next five years, a live countdown and gifts for the kitchen.",
    "accent": "#2F6F8F",
    "title": "When Is Pancake Day {year}? Shrove Tuesday Date and Countdown",
    "description": "Pancake Day {year} is on {date_long}. See Shrove Tuesday dates for the next five years, a live countdown, why the date moves and how much batter to make.",
    "h1": "When is Pancake Day {year}?",
    "answer": "Pancake Day {year} is on <strong>{date_long}</strong>. It's also called Shrove Tuesday, and Lent starts the next day.",
    "rule": "Pancake Day is always a Tuesday, 47 days before Easter Sunday. Easter moves about from year to year and Pancake Day "
            "goes with it, so it can be as early as 3 February or as late as 9 March.",
    "worked": "For example, Easter Sunday in {year} is {easter_sunday}. Count back 47 days and you get {pancake_day}, "
              "with Ash Wednesday the day after, on {ash_wednesday}.",
    "table_title": "Pancake Day dates for the next five years",
    "extra": [
        ("Why do we eat pancakes on Shrove Tuesday?",
         "Christians used to give up foods like eggs and butter for Lent, and making pancakes was an easy way to finish "
         "them off first. The name Shrove Tuesday comes from shriving, which meant confessing your sins to a priest and being "
         "forgiven. A bell was rung to call people to church, and it became known as the pancake bell."),
        ("How much pancake batter do I need?",
         "The National Trust's recipe makes six to eight thin pancakes from 125g of plain flour and 300ml of milk. It also has two "
         "medium eggs, 25g of melted butter and a teaspoon of salt. If four of you want three each, double it."),
        ("Is Pancake Day a bank holiday?",
         "No. It's an ordinary working day across the UK, so shops keep their usual Tuesday hours."),
        ("Is it the same day as Mardi Gras?",
         "Yes. Mardi Gras is French for \"Fat Tuesday\" and it's the same day, the last one before Lent."),
        ("What is a pancake race?",
         "People run with a frying pan and toss a pancake on the way. The best known is at Olney in Buckinghamshire, over 415 "
         "yards. The story there is that in about 1445 a woman heard the church bell while she was cooking and ran to the "
         "service in her apron, still holding the pan. English Heritage says nobody knows if that's true."),
    ],
    # Links to other pages here, written as HTML.
    "links_html": 'The <a href="/easter">Easter dates page</a> explains how Easter Sunday is worked out. '
                  '<a href="/mothers-day">Mother\'s Day in the UK</a> is always 26 days after Pancake Day.',
    "show_us": False,
    "gifts": [
        ("Personalised aprons", "noths", "personalised apron"),
        ("Children's aprons", "noths", "childrens apron"),
        ("Personalised recipe books", "noths", "personalised recipe book"),
        ("Mixing bowls", "noths", "mixing bowl"),
        ("Pancake and crepe pans", "amazon", "crepe pan"),
        ("Lemon squeezers", "amazon", "lemon squeezer"),
    ],
    "related_note": None,
}

SOURCES = [
    ("English Heritage: pancakes for Shrove Tuesday", "https://www.english-heritage.org.uk/members-area/kids/kids-rule-makes-and-bakes/pancakes-shrove-tuesday"),
    ("Historic UK: Pancake Day", "https://www.historic-uk.com/CultureUK/Pancake-Day/"),
    ("National Trust: traditional pancakes recipe", "https://nationaltrust.org.uk/recipes/traditional-pancakes"),
    ("Kansas Historical Society: Liberal and Olney pancake race", "https://www.kansashistory.gov/kansapedia/liberal-pancake-race/18238"),
]
PANCAKE_DAY["sources"] = SOURCES
PANCAKE_DAY["data_file"] = "tools/pancake_day.py"
