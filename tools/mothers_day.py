"""Mother's Day page (/mothers-day): copy, card messages, sources and gift ideas.

No date is typed in here. tools/occasions.py adds the date rule and puts this in OCCASIONS, and
build_occasion() in tools/build.py fills the {placeholders} from the calculated dates.
Gift tuples are (label, shop, search term), the same as anniversaries.py.
"""

MOTHERS_DAY = {
    "key": "mothers-day",
    "name": "Mother's Day",
    "short": "Mother's Day",
    "accent": "#C25B78",
    "blurb": "The UK date for the next five years, a live countdown, gift ideas by who they are from and for, and what to write in the card.",
    "title": "When Is Mother's Day {year}? UK Date, Gifts and Card Messages",
    "description": "Mother's Day in the UK is on {date_long}. See the next five years, a live countdown, Mother's Day gift ideas and what to write in the card.",
    "h1": "When is Mother's Day {year} in the UK?",
    "answer": "Mother's Day (Mothering Sunday) in the UK is on <strong>{date_long}</strong>.",
    "rule": "In the UK, Mother's Day is Mothering Sunday: the fourth Sunday of Lent, which is always exactly three weeks "
            "before Easter Sunday. Easter moves every year, so Mother's Day moves with it, and it can be any date from "
            "1 March to 4 April.",
    "worked": "For example, Easter Sunday {year} is {easter_sunday}, so Mother's Day is three weeks earlier, on {uk_day}. "
              "The American Mother's Day that year is {us_day}.",
    "extra": [
        ("Why the UK date is different from the US",
         "They began as two separate days. Mothering Sunday belongs to the church calendar, so it follows Easter. The American "
         "Mother's Day was started by Anna Jarvis, and in 1914 President Woodrow Wilson made it official on the second "
         "Sunday in May. Canada, Australia and many other countries use the May date too, while Ireland keeps the same date as the "
         "UK. If your mum lives abroad, check which one she goes by."),
        ("Where Mothering Sunday comes from",
         "People used to go back to their \"mother\" church, often the one where they were baptised, in the middle of Lent. "
         "Servants given a rare day off could visit their mothers too, and simnel cake was a traditional present. The custom "
         "had faded by the early 1900s. Constance Smith from Nottinghamshire read about the American plans for a Mother's Day in 1913 "
         "and campaigned to bring back Mothering Sunday instead."),
        ("When should I post a Mother's Day card?",
         "Letters aren't delivered on Sundays, so the card needs to arrive by the Saturday, {saturday_before}. Second Class letters aren't "
         "delivered on Saturdays either, only on alternate weekdays, so allow a few extra days if you use a Second Class stamp."),
    ],
    # Links to other pages here, written as HTML.
    "links_html": 'See <a href="/easter">when Easter is</a> for the dates that set this one, or put it on a free '
                  '<a href="/calendar">UK calendar</a> with your family\'s birthdays. '
                  'We also looked at <a href="/mothers-day-searches">what the UK searches for before Mother\'s Day</a>.',
    "show_us": True,
    "gifts": [
        ("Flowers delivered", "noths", "mothers day flowers"),
        ("Personalised gifts for mum", "noths", "personalised mum gift"),
        ("Afternoon tea gifts", "noths", "afternoon tea gift"),
        ("Birthstone jewellery", "noths", "birthstone necklace"),
        ("Pamper gift sets", "amazon", "pamper gift set for women"),
        ("Mother's Day cards", "amazon", "mothers day card"),
    ],
    "related_note": "Her birthstone makes an easy personal touch.",
    # Words tools/products.py normally blocks that are fine in a product name for this page.
    "allow": {"child", "children", "kid", "baby"},
    "guide_link": "ideas from the children, for a new mum, for a grandmother and for a mum who has everything",
    "guide_notes": {
        "children": "A drawing or a handprint costs nothing and makes a good keepsake. These ideas give a child something to make, "
                    "choose or put their own words in. A grown-up will need to do the ordering.",
        "new-mum": "On her first Mother's Day, the baby can't do the shopping, so it falls to a partner, a parent or a friend. "
                   "Something that marks the year works well, and so does anything that makes an ordinary day with a small baby easier.",
        "grandmother": "Photos and names of the grandchildren make the present hers. If she already has plenty of ornaments, "
                       "flowers or food won't need a shelf.",
        "everything": "If she says she doesn't want anything, choose something she can use up or do. A day out together also counts, "
                      "and you can write the plan in the card.",
    },
    "guides": [
        ("children", "Mother's Day gifts from the children", [
            ("Made by them", [
                ("Children's drawings printed on a gift", "noths", "childrens drawing gift"),
                ("Handprint and footprint kits", "amazon", "handprint kit for kids"),
                ("Mother's Day craft kits", "amazon", "mothers day craft kit for kids"),
            ]),
            ("Chosen by them", [
                ("Books about mum to fill in", "amazon", "what i love about mum book fill in"),
                ("Personalised mugs for mum", "noths", "personalised mum mug"),
                ("Plants and seeds to grow together", "noths", "grow your own gift"),
            ]),
        ]),
        ("new-mum", "First Mother's Day gifts for a new mum", [
            ("To keep", [
                ("Personalised first Mother's Day gifts", "noths", "first mothers day gift"),
                ("Name and initial necklaces", "noths", "personalised initial necklace"),
                ("Photo frames with the baby's name", "noths", "personalised photo frame"),
            ]),
            ("To make the day easier", [
                ("Letterbox food hampers", "noths", "letterbox hamper"),
                ("Insulated mugs that keep tea hot", "amazon", "insulated mug with lid"),
                ("Soft dressing gowns", "amazon", "womens soft dressing gown"),
            ]),
        ]),
        ("grandmother", "Mother's Day gifts for a grandmother", [
            ("With the grandchildren in it", [
                ("Personalised grandma gifts", "noths", "personalised grandma gift"),
                ("Family tree prints", "noths", "family tree print"),
                ("Photo albums", "noths", "leather photo album personalised"),
            ]),
            ("For the table or the garden", [
                ("Spring flowers delivered", "noths", "spring flowers delivery"),
                ("Simnel cake", "amazon", "simnel cake"),
                ("Gardening gifts", "noths", "gardening gift"),
            ]),
        ]),
        ("everything", "Gifts for a mum who has everything", [
            ("Something to do", [
                ("Afternoon tea for two", "noths", "afternoon tea for two"),
                ("Pottery classes", "noths", "pottery class experience"),
                ("Experience days for two", "noths", "experience day for two"),
            ]),
            ("Something that gets used up", [
                ("Tea and coffee gift sets", "noths", "tea gift set"),
                ("Luxury chocolates", "noths", "luxury chocolate gift"),
                ("Candle gift sets", "noths", "luxury candle gift set"),
            ]),
        ]),
    ],
    "messages_title": "What to write in a Mother's Day card",
    "messages_intro": "Thank her for one particular thing, in the words you'd use if she were in the room. Two sentences are enough. "
                      "Copy any of these, or swap in your own detail.",
    "messages": [
        ("Short and simple", [
            "Happy Mother's Day, Mum. Thank you for everything, and I do mean everything.",
            "Lots of love today, and thank you for always picking up the phone.",
            "To the person I still ring first. Happy Mother's Day.",
        ]),
        ("With a memory in it", [
            "I still think about our days at [place]. Thank you for making ordinary weekends feel like holidays.",
            "I made your [recipe] last week and it nearly tasted right. Happy Mother's Day to the one who does it properly.",
            "You were right about [thing]. It only took me until now to say so.",
        ]),
        ("From young children", [
            "To Mummy. I love you more than [favourite thing]. Love from [name].",
            "Happy Mother's Day, Mummy. My favourite thing we do together is [their answer].",
        ]),
        ("For a first Mother's Day", [
            "Happy first Mother's Day. [Baby's name] is lucky to have you, and so am I.",
            "Your first Mother's Day! You're doing brilliantly, even on the days it doesn't feel like it.",
        ]),
        ("For a grandmother", [
            "Happy Mother's Day, Nan. Thank you for the stories, the biscuits and never minding the mess.",
            "To Grandma, with love from all of us. We're looking forward to seeing you soon.",
        ]),
        ("For someone who has been like a mum", [
            "You didn't have to look after me the way you did. Thank you. I'm thinking of you today.",
            "Happy Mother's Day to my stepmum. I'm really glad you're in our family.",
        ]),
        ("Funny", [
            "Happy Mother's Day from your favourite. Don't tell the others.",
            "Thank you for not giving my bedroom away until I'd nearly left the street.",
        ]),
        ("If the day is hard for her", [
            "I know today isn't an easy one. I'm thinking of you, and of your mum.",
            "No need to reply. I just wanted you to know you're on my mind today.",
        ]),
    ],
}

SOURCES = [
    ("Oxford University Press: Constance Smith and Mothering Sunday", "https://blog.oup.com/2013/03/constance-smith-mothering-sunday-mothers-day/"),
    ("Country Life: Mothering Sunday and Mother's Day", "https://www.countrylife.co.uk/comment-opinion/curious-questions-are-mothering-sunday-and-mothers-day-the-same-thing-240503"),
    ("Ofcom: letter delivery days", "https://www.ofcom.org.uk/post/royal-mail/reforming-the-postal-service-so-it-delivers-what-people-need"),
]
MOTHERS_DAY["sources"] = SOURCES
MOTHERS_DAY["data_file"] = "tools/mothers_day.py"
