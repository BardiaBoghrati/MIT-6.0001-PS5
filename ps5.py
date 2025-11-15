# 6.0001/6.00 Problem Set 5 - RSS Feed Filter
# Name:
# Collaborators:
# Time:

import feedparser
import string
import time
import threading
from project_util import translate_html
from mtTkinter import *
from datetime import datetime
import pytz


#-----------------------------------------------------------------------

#======================
# Code for retrieving and parsing
# Google and Yahoo News feeds
# Do not change this code
#======================

def process(url):
    """
    Fetches news items from the rss url and parses them.
    Returns a list of NewsStory-s.
    """
    feed = feedparser.parse(url)
    entries = feed.entries
    ret = []
    for entry in entries:
        guid = entry.guid
        title = translate_html(entry.title)
        link = entry.link
        description = translate_html(entry.description)
        pubdate = translate_html(entry.published)

        try:
            pubdate = datetime.strptime(pubdate, "%a, %d %b %Y %H:%M:%S %Z")
            pubdate.replace(tzinfo=pytz.timezone("GMT"))
          #  pubdate = pubdate.astimezone(pytz.timezone('EST'))
          #  pubdate.replace(tzinfo=None)
        except ValueError:
            pubdate = datetime.strptime(pubdate, "%a, %d %b %Y %H:%M:%S %z")

        newsStory = NewsStory(guid, title, description, link, pubdate)
        ret.append(newsStory)
    return ret

#======================
# Data structure design
#======================

# Problem 1

class NewsStory(object):

    def __init__(self, guid, title, description, link, pubdate):
        """
        initialize a NewsStory object with the fields specified:
            guid (string): A globally unique identifier for this news story.
            title (string): The news story's headline.
            description (string): A paragraph or so summarizing the news story.
            link (string): A link to a website with the entire story.
            pubDate (datetime): Date the news was published
        """
        self.guid = guid
        self.title = title
        self.description = description
        self.link = link
        self.pubdate = pubdate

    def get_guid(self):
        """
        Returns the guid (string) for this news story
        """

        return self.guid

    def get_title(self):
        """
        Returns the title (string) of this news story
        """

        return self.title

    def get_description(self):
        """
        Returns the description (string) for this news story
        """

        return self.description

    def get_link(self):
        """
        Returns the web link (string) to the contents of this news story
        """

        return self.link

    def get_pubdate(self):
        """
        Returns the publication date (datetime) of this news story
        """

        return self.pubdate


#======================
# Triggers
#======================

class Trigger(object):
    def evaluate(self, story):
        """
        Returns True if an alert should be generated
        for the given news item, or False otherwise.
        """
        # DO NOT CHANGE THIS!
        raise NotImplementedError

# PHRASE TRIGGERS

# Problem 2
class PhraseTrigger(Trigger):
    def __init__(self, phrase):
        """
        Initializes a case-insensitive PhraseTrigger object with an associated phrase.
        
        Assumes phrase is a string representing one or more words each separated by a single space containing no punctuations
        """

        self.phrase = phrase.lower() #maintain case-insensivity

    def is_phrase_in(self, text):
        """
        Returns True given that each word in self.phrase is present in its etirety without regards to case, and appears consecutively in the text, separated
            only by spaces or punctuation; otherwise, returns False.
        """

        text = text.lower() #maintain case-insensivity

        #replace all punctuations in text with single white space
        for punct in string.punctuation:
            text = text.replace(punct, ' ')

        words_in_text = text.split()
        words_in_phrase = self.phrase.split()

        text_phrase_start = 0
        text_phrase_end = len(words_in_phrase) #exclusive

        while text_phrase_end <= len(words_in_text):
            if words_in_text[text_phrase_start : text_phrase_end] == words_in_phrase:
                return True
            text_phrase_start += 1
            text_phrase_end = text_phrase_start + len(words_in_phrase)

        return False


# Problem 3
class TitleTrigger(PhraseTrigger):
    """
    A PhraseTrigger that generates an alert when the phrase associted with it is contained within a
    given news story's title.
    """
    
    def evaluate(self, story):
        return self.is_phrase_in(story.get_title())

# Problem 4
class DescriptionTrigger(PhraseTrigger):
    def evaluate(self, story):
        return self.is_phrase_in(story.get_description())

# TIME TRIGGERS

# Problem 5
# Constructor:
#        Input: Time has to be in EST and in the format of "%d %b %Y %H:%M:%S".
#        Convert time from string to a datetime before saving it as an attribute.
class TimeTrigger(Trigger):
    time_format = "%d %b %Y %H:%M:%S"
    time_zone = pytz.timezone('EST')
    
    def __init__(self, time):
        """
        Initializes a TimeTrigger object.
        
        Assumes time (string) to be EST and in format of "3 Oct 2016 17:00:10".
        """

        self.time = datetime.strptime(time, TimeTrigger.time_format).replace(tzinfo=TimeTrigger.time_zone)
        
        

# Problem 6
class BeforeTrigger(TimeTrigger):
    def evaluate(self, story):
        return story.get_pubdate().replace(tzinfo=TimeTrigger.time_zone) < self.time

class AfterTrigger(TimeTrigger):
    def evaluate(self, story):
        return story.get_pubdate().replace(tzinfo=TimeTrigger.time_zone) > self.time


# COMPOSITE TRIGGERS

# Problem 7
class NotTrigger(Trigger):
    def __init__(self, other):
        self.other = other

    def evaluate(self, story):
        return not self.other.evaluate(story)

# Problem 8
class AndTrigger(Trigger):
    def __init__(self, other_left, other_right):
        self.other_left = other_left
        self.other_right = other_right

    def evaluate(self, story):
        return self.other_left.evaluate(story) and self.other_right.evaluate(story)

# Problem 9
class OrTrigger(Trigger):
    def __init__(self, other_left, other_right):
        self.other_left = other_left
        self.other_right = other_right

    def evaluate(self, story):
        return self.other_left.evaluate(story) or self.other_right.evaluate(story)


#======================
# Filtering
#======================

# Problem 10
def filter_stories(stories, triggerlist):
    """
    Takes in a list of NewsStory instances.

    Returns: a list of only the stories for which a trigger in triggerlist fires.
    """
    filtered_stories = []
    
    for story in stories:
        for trigger in triggerlist:
            if trigger.evaluate(story):
                filtered_stories.append(story)
                break

    return filtered_stories
    


#======================
# User-Specified Triggers
#======================
# Problem 11
def read_trigger_config(filename):
    """
    filename: the name of a trigger configuration file

    Returns: a list of trigger objects specified by the trigger configuration
        file.
    """
    # We give you the code to read in the file and eliminate blank lines and
    # comments. You don't need to know how it works for now!
    trigger_file = open(filename, 'r')
    lines = []
    for line in trigger_file:
        line = line.rstrip()
        if not (len(line) == 0 or line.startswith('//')):
            lines.append(line)

    # TODO: Problem 11
    # line is the list of lines that you need to parse and for which you need
    # to build triggers
    def define_named_trigger(elements):
        #elements: a list containing the elements of the trigger definition
        #Returns: associates the name and trigger pair specified in elements
        #   within environment
        
        name = elements[0]
        trigger_type = elements[1]
        arguments = elements[2:]
        
        def create_trigger():
            def create_title_trigger(phrase): return TitleTrigger(phrase)
            def create_description_trigger(phrase): return DescriptionTrigger(phrase)
            def create_after_trigger(time): return AfterTrigger(time)
            def create_before_trigger(time): return BeforeTrigger(time)
            def create_not_trigger(trigger_name): return NotTrigger(environment[trigger_name])
            def create_and_trigger(trigger_name1, trigger_name2):
                return AndTrigger(environment[trigger_name1], environment[trigger_name2])
            def create_or_trigger(trigger_name1, trigger_name2):
                return OrTrigger(environment[trigger_name1], environment[trigger_name2])
                    
            creators = {'TITLE': create_title_trigger,
                        'DESCRIPTION': create_description_trigger,
                        'AFTER': create_after_trigger,
                        'BEFORE': create_before_trigger,
                        'NOT': create_not_trigger,
                        'AND': create_and_trigger,
                        'OR': create_or_trigger}

            return creators[trigger_type](*arguments)

        environment[name] = create_trigger()
    
    def add_to_triggerlist(elements):
        trigger_names = elements[1:]
        for trigger_name in trigger_names:
            trigger = environment[trigger_name]
            triggerlist.append(trigger)

    environment = {} #assocites triggers with trigger names
    triggerlist = []
    for line in lines:
        elements = line.split(',')
        if elements[0] == 'ADD':
            add_to_triggerlist(elements)
        else:
            define_named_trigger(elements)

    return triggerlist



SLEEPTIME = 120 #seconds -- how often we poll

def main_thread(master):
    # A sample trigger list - you might need to change the phrases to correspond
    # to what is currently in the news
    try:
        #t1 = TitleTrigger("Michigan")
        #t2 = DescriptionTrigger("Covid")
        #t3 = DescriptionTrigger("Omicron")
        #t4 = AndTrigger(t2, t3)
        #triggerlist = [t1, t4]

        # Problem 11
        # TODO: After implementing read_trigger_config, uncomment this line 
        #triggerlist = read_trigger_config('triggers.txt')
        triggerlist = read_trigger_config('debate_triggers.txt')
        
        # HELPER CODE - you don't need to understand this!
        # Draws the popup window that displays the filtered stories
        # Retrieves and filters the stories from the RSS feeds
        frame = Frame(master)
        frame.pack(side=BOTTOM)
        scrollbar = Scrollbar(master)
        scrollbar.pack(side=RIGHT,fill=Y)

        t = "Google & Yahoo Top News"
        title = StringVar()
        title.set(t)
        ttl = Label(master, textvariable=title, font=("Helvetica", 18))
        ttl.pack(side=TOP)
        cont = Text(master, font=("Helvetica",14), yscrollcommand=scrollbar.set)
        cont.pack(side=BOTTOM)
        cont.tag_config("title", justify='center')
        button = Button(frame, text="Exit", command=root.destroy)
        button.pack(side=BOTTOM)
        guidShown = []
        def get_cont(newstory):
            if newstory.get_guid() not in guidShown:
                cont.insert(END, newstory.get_title()+"\n", "title")
                cont.insert(END, "\n---------------------------------------------------------------\n", "title")
                cont.insert(END, newstory.get_description())
                cont.insert(END, "\n*********************************************************************\n", "title")
                guidShown.append(newstory.get_guid())

        while True:

            print("Polling . . .", end=' ')
            # Get stories from Google's Top Stories RSS news feed
            stories = process("http://news.google.com/news?output=rss")

            # Get stories from Yahoo's Top Stories RSS news feed
            #stories.extend(process("http://news.yahoo.com/rss/topstories"))

            stories = filter_stories(stories, triggerlist)

            list(map(get_cont, stories))
            scrollbar.config(command=cont.yview)


            print("Sleeping...")
            time.sleep(SLEEPTIME)

    except Exception as e:
        print(e)


if __name__ == '__main__':
    root = Tk()
    root.title("Some RSS parser")
    t = threading.Thread(target=main_thread, args=(root,))
    t.start()
    root.mainloop()

