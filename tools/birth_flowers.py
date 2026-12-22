# Birth flower data for Paper to Pearl.
# The list most UK florists and gardening sites use, with the common alternatives.
# Each entry: month, main flower, second flower, other names some lists use (or ""),
# tint hex, main flower meaning, second flower meaning, short note, gift ideas.
# Gift idea: (label, shop, search term). shop is "noths" or "amazon".
# Meanings vary between sources; these are the ones the sources below share most often.

MONTHS = [
    ("January", "Carnation", "Snowdrop", "", "#D9487A",
     "love and devotion", "hope",
     "Carnations come in almost every colour, and the meaning changes with the colour. Snowdrops are often the first flowers out in a British January.",
     [("January birth flower necklace", "noths", "january birth flower necklace"),
      ("Carnation birth flower print", "noths", "january birth flower print"),
      ("Snowdrop bulbs to plant", "amazon", "snowdrop bulbs")]),
    ("February", "Violet", "Iris", "Primrose", "#6B4FA0",
     "faithfulness and modesty", "faith, wisdom and hope",
     "Violets are small scented flowers, usually purple. Most florists pair them with iris, and some older lists give primrose instead.",
     [("February birth flower necklace", "noths", "february birth flower necklace"),
      ("Violet birth flower print", "noths", "february birth flower print"),
      ("Iris bulbs to plant", "amazon", "iris bulbs")]),
    ("March", "Daffodil", "Jonquil", "", "#D9A514",
     "new beginnings", "",
     "Daffodils are the national flower of Wales and one of the first signs of spring in the UK. Jonquil, a smaller scented kind of narcissus, is the second flower on some lists.",
     [("March birth flower necklace", "noths", "march birth flower necklace"),
      ("Daffodil birth flower print", "noths", "march birth flower print"),
      ("Daffodil bulbs to plant", "amazon", "daffodil bulbs")]),
    ("April", "Daisy", "Sweet pea", "", "#B07CC6",
     "innocence", "gratitude and blissful pleasure",
     "Daisy and sweet pea share April, and sweet peas are climbers people grow for their scent and soft colours.",
     [("April birth flower necklace", "noths", "april birth flower necklace"),
      ("Daisy birth flower print", "noths", "april birth flower print"),
      ("Sweet pea seeds", "amazon", "sweet pea seeds")]),
    ("May", "Lily of the valley", "Hawthorn", "", "#5E9E5A",
     "the return of happiness", "hope",
     "Lily of the valley has tiny white bell-shaped flowers and a strong scent. Hawthorn, also called may blossom, flowers in British hedgerows in May.",
     [("May birth flower necklace", "noths", "may birth flower necklace"),
      ("Lily of the valley birth flower print", "noths", "may birth flower print"),
      ("Lily of the valley plants", "amazon", "lily of the valley plants")]),
    ("June", "Rose", "Honeysuckle", "", "#C2334D",
     "love, though each colour has its own meaning", "lasting love",
     "Rose is June's flower, and its colour changes the message: red for love, yellow for friendship, white for loyalty. Honeysuckle is the second flower.",
     [("June birth flower necklace", "noths", "june birth flower necklace"),
      ("Rose birth flower print", "noths", "june birth flower print"),
      ("Rose bush to plant", "amazon", "rose bush plant")]),
    ("July", "Larkspur", "Water lily", "Delphinium", "#4A68B8",
     "an open heart and a cheerful spirit", "purity",
     "Larkspur grows in tall spikes of blue, purple, pink or white flowers. It is a close relative of the delphinium, which some lists give instead.",
     [("July birth flower necklace", "noths", "july birth flower necklace"),
      ("Larkspur birth flower print", "noths", "july birth flower print"),
      ("Larkspur seeds", "amazon", "larkspur seeds")]),
    ("August", "Gladiolus", "Poppy", "", "#E2603F",
     "strength of character", "remembrance and imagination",
     "Gladiolus grows in tall spikes, and its name comes from the Latin for sword, after the shape of its leaves. Poppy is the second flower.",
     [("August birth flower necklace", "noths", "august birth flower necklace"),
      ("Gladiolus birth flower print", "noths", "august birth flower print"),
      ("Gladiolus bulbs to plant", "amazon", "gladiolus bulbs")]),
    ("September", "Aster", "Morning glory", "", "#8A5FB5",
     "love and wisdom", "affection",
     "Aster takes its name from the Greek word for star, after the shape of the flower. Morning glory is a climber whose flowers open in the morning.",
     [("September birth flower necklace", "noths", "september birth flower necklace"),
      ("Aster birth flower print", "noths", "september birth flower print"),
      ("Aster plants", "amazon", "aster plants")]),
    ("October", "Marigold", "Cosmos", "", "#E07A10",
     "warmth and creativity", "harmony",
     "Marigolds are bright orange and yellow and flower well into autumn. Cosmos, the second flower, takes its name from the Greek for order and harmony.",
     [("October birth flower necklace", "noths", "october birth flower necklace"),
      ("Marigold birth flower print", "noths", "october birth flower print"),
      ("Cosmos seeds", "amazon", "cosmos seeds")]),
    ("November", "Chrysanthemum", "", "", "#B8691F",
     "friendship and joy", "",
     "Chrysanthemum is November's only flower in most lists, and its name means golden flower in Greek.",
     [("November birth flower necklace", "noths", "november birth flower necklace"),
      ("Chrysanthemum birth flower print", "noths", "november birth flower print"),
      ("Chrysanthemum plants", "amazon", "chrysanthemum plants")]),
    ("December", "Holly", "Narcissus", "Paperwhite", "#2E7D4F",
     "protection and good fortune", "new beginnings",
     "Holly is December's flower and narcissus, usually the white paperwhite, is the second. Both are a familiar sight at Christmas.",
     [("December birth flower necklace", "noths", "december birth flower necklace"),
      ("Holly birth flower print", "noths", "december birth flower print"),
      ("Paperwhite bulbs to grow indoors", "amazon", "paperwhite narcissus bulbs")]),
]

# Page copy. {answer} and {example} are filled by the build from MONTHS.
INTRO = ("Most months also have a second flower, and a few lists swap one flower for another. "
         "Choose a month to see what its flowers mean, with some gift ideas to match.")

MONTH_FLOWERS = [
    "A month flower, or birth flower, is the flower linked to the month someone was born in, much like a birthstone. "
    "People give them as birthday flowers or look for them on jewellery and prints.",
    "Many of the flowers are in season around their month in the UK, such as snowdrops in January, daffodils in March, "
    "roses in June and chrysanthemums in November. Others, like the January carnation, are florists' flowers you can buy all year.",
    "There is no single official list. Florists and gardening sites mostly agree on the main flower for each month, "
    "but they differ on the second one. February is violet with iris on most UK lists and violet with primrose on some older ones, "
    "July is sometimes delphinium instead of larkspur, and March sometimes adds jonquil. The table shows these alternatives.",
]

MEANINGS_INTRO = ("Most of the meanings people quote today come from the language of flowers, which was popular in Victorian Britain. "
                  "Sources word them a little differently, so these are the meanings they share most often.")

FAQ = [
    ("What is my birth flower?",
     "{answer} The table on this page also gives each month's second flower."),
    ("Why do some months have two birth flowers?",
     "There is no official list, and flowers were added to it over time, so most months ended up with a second one. "
     "November is the main exception, with chrysanthemum alone."),
    ("Do birth flowers and birthstones go together?",
     "They are separate lists, but both are linked to the birth month, so they work well together. "
     "A July birthday could have larkspur and a ruby, for example. See the birthstone finder for each month's stone."),
]

SOURCES = [
    ("The Old Farmer's Almanac: birth month flowers and their meanings", "https://www.almanac.com/content/birth-month-flowers-and-their-meanings"),
    ("Bloom & Wild: birth month flowers guide", "https://bloomandwild.com/birth-month-flowers-guide-whats-my-birth-flower"),
    ("Ideal Home: birth month flowers", "https://www.idealhome.co.uk/garden/garden-advice/birth-month-flowers"),
]
