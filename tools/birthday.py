# Birthday profile page (/birthday) for Paper to Pearl.
# The birthstone and birth flower for each month come from birthstones.py and birth_flowers.py.
# This file holds the star sign dates, the Monday's child rhyme and the page copy.

# Western (tropical) sun signs. Astrostyle, Cafe Astrology and the Farmers' Almanac all give these
# same dates (checked 29 Dec 2026), and all three say the changeover can move by a day from year to year.
# Each entry: sign, (start month, start day), (end month, end day), element, symbol.
SIGNS = [
    ("Capricorn", (12, 22), (1, 19), "Earth", "goat"),
    ("Aquarius", (1, 20), (2, 18), "Air", "water bearer"),
    ("Pisces", (2, 19), (3, 20), "Water", "fish"),
    ("Aries", (3, 21), (4, 19), "Fire", "ram"),
    ("Taurus", (4, 20), (5, 20), "Earth", "bull"),
    ("Gemini", (5, 21), (6, 20), "Air", "twins"),
    ("Cancer", (6, 21), (7, 22), "Water", "crab"),
    ("Leo", (7, 23), (8, 22), "Fire", "lion"),
    ("Virgo", (8, 23), (9, 22), "Earth", "maiden"),
    ("Libra", (9, 23), (10, 22), "Air", "scales"),
    ("Scorpio", (10, 23), (11, 21), "Water", "scorpion"),
    ("Sagittarius", (11, 22), (12, 21), "Fire", "archer"),
]

# Star sign gift ideas, the same three for every sign: (label, shop, search term) with {sign} filled in.
SIGN_GIFTS = [
    ("{sign} necklace", "noths", "{sign} necklace"),
    ("{sign} constellation print", "noths", "{sign} constellation print"),
    ("{sign} gifts", "amazon", "{sign} gifts"),
]

# "Monday's Child", as most people know it today (first printed in 1836, so long out of copyright).
RHYME = [
    ("Monday", "Monday's child is fair of face"),
    ("Tuesday", "Tuesday's child is full of grace"),
    ("Wednesday", "Wednesday's child is full of woe"),
    ("Thursday", "Thursday's child has far to go"),
    ("Friday", "Friday's child is loving and giving"),
    ("Saturday", "Saturday's child works hard for a living"),
    ("Sunday", "the child that is born on Sabbath day is bonny and blithe, good and gay"),
]

# Dates the page uses as examples: the first sentence, and the worked example under the table.
EXAMPLE = (1990, 5, 3)
WORKED = (1985, 12, 25)
FIRST_YEAR = 1900

# Page copy. The build writes the first sentence from the data and EXAMPLE.
INTRO = ("Put in any birthday from 1900 onwards to see yours, along with that day's line from the Monday's child rhyme "
         "and the weekday your next birthday lands on. There are a few gift ideas to go with each.")

RHYME_NOTES = [
    "The rhyme was first printed in Anna Eliza Bray's Traditions of Devonshire in 1836, and the version most people know today "
    "is the one in the table. Older versions don't all agree. One printed in Harper's Weekly in 1887 makes Friday's child "
    "full of woe, and some from the 19th century end with a child born on Christmas Day instead of the Sabbath.",
]

SIGN_NOTES = [
    "The star signs here are the Western sun signs, which go by where the sun was in the zodiac on the day you were born. "
    "The sun moves into the next sign on a slightly different day each year, so if your birthday is the first or last day "
    "of a sign, some lists will put you in the sign next door. Astrologers call that being born on the cusp, and it takes "
    "your time and place of birth to settle it.",
]

LEAP_NOTE = ("A leap day birthday gets a weekday and a sign like any other date, and February's {stone} and {flower}. "
             "In the years without a 29 February, most people born on it celebrate on 28 February or 1 March.")

FAQ = [
    ("What day of the week was I born?",
     "Enter your date of birth in the finder at the top of this page and it shows the weekday straight away. "
     "It works for any date from 1900, using the calendar the UK uses today."),
    ("What star sign am I?",
     "It depends on the day as well as the month, because the signs change over around the 20th of each month. "
     "{aries} runs from {aries_start} to {aries_end}, for example. The table on this page gives the dates for all twelve."),
    ("Does the day you were born on mean anything?",
     "Only in folklore. The Monday's child rhyme gives each day a trait, and people like to quote it in birthday cards, "
     "but nobody means it to be taken seriously."),
]

SOURCES = [
    ("Wikipedia: Monday's Child", "https://en.wikipedia.org/wiki/Monday%27s_Child"),
    ("Astrostyle: zodiac sign dates", "https://astrostyle.com/zodiac-sign-dates/"),
    ("Cafe Astrology: signs of the zodiac", "https://cafeastrology.com/articles/signsofthezodiac.html"),
    ("Farmers' Almanac: zodiac signs and dates", "https://www.farmersalmanac.com/birthday-astrology"),
]
