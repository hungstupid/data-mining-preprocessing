"""Fixed text normalization rules shared by the E-commerce notebooks."""
from functools import cache, wraps
import html
import re
import unicodedata

import pandas as pd

def preserve_missing(function):
    @wraps(function)
    def safe(value):
        if value is None or pd.isna(value): return pd.NA
        if not isinstance(value,str): raise TypeError("Expected a string or a missing scalar")
        return function(value)
    return safe

@preserve_missing
def unicode_nfkc(text): return unicodedata.normalize("NFKC",text)

@preserve_missing
def lowercase(text): return text.lower()

# Fixed common HTML tag names, followed by a tag boundary; quoted attributes are supported.
# No generic <.*?> deletion: <5, <10cm> and unknown tag-shaped strings survive this step.
HTML_TAG_RE=re.compile(
    r"<\s*/?\s*(?:a|abbr|b|blockquote|br|div|em|font|h[1-6]|hr|i|img|li|ol|p|s|small|span|strong|sub|sup|table|tbody|td|th|thead|tr|u|ul)"
    r"(?=[\s/>])(?:[^<>\"']|\"[^\"]*\"|'[^']*')*>",re.IGNORECASE)

@preserve_missing
def remove_html_tags(text): return HTML_TAG_RE.sub(" ",text)

@preserve_missing
def decode_entities(text):
    """Decode entities and strip recognized tags exposed by decoding."""
    return HTML_TAG_RE.sub(" ", html.unescape(text))

URL_RE=re.compile(r"\b(?:https?://|www\.)[^\s<>]+",re.IGNORECASE)
@preserve_missing
def remove_urls(text):
    def replace(match):
        value=match.group();trimmed=value.rstrip(".,;:!?)]}")
        return " "+value[len(trimmed):]  # Preserve candidate sentence-final punctuation.
    return URL_RE.sub(replace,text)

@preserve_missing
def remove_mentions(text): return re.sub(r"(?<!\w)@\w+"," ",text)

@preserve_missing
def remove_hashtag_marker(text): return re.sub(r"(?<!\w)#(?=\w)","",text)

HASH_TOKEN = re.compile(r"(?<!\w)#(\w+)")
NUMBER_REFERENCE = re.compile(r"\d+[A-Za-z]?")
PRODUCT_REFERENCE = re.compile(r"\b(?:sku|model|code|part(?:\s+(?:number|no\.?))?)\s*:?\s*$", re.I)


@preserve_missing
def remove_hashtags(text):
    """Remove hashtag bodies and preserve numbered references and explicit product codes."""
    def replace(match):
        token = match[1]
        if NUMBER_REFERENCE.fullmatch(token):
            return token
        if any(char.isdecimal() for char in token) and PRODUCT_REFERENCE.search(text[:match.start()]):
            return token
        return " "

    return HASH_TOKEN.sub(replace, text)

# Keep identifier/measurement punctuation, rather than erasing all non-alphanumerics.
KEPT_SYMBOLS=set("'\"_-./+%<>=×°±")
SYMBOL_TRANSLATION=str.maketrans({"’":"'","‘":"'","“":'"',"”":'"',"–":"-","—":"-"})
@preserve_missing
def conditional_symbols(text):
    mapped=text.translate(SYMBOL_TRANSLATION)
    return "".join(c if c.isalnum() or c.isspace() or c in KEPT_SYMBOLS else " " for c in mapped)

@preserve_missing
def keep_numbers(text): return text

STANDALONE_NUMBER_RE=re.compile(r"(?<!\S)[+-]?\d+(?:[.,]\d+)*(?!\S)")
@preserve_missing
def drop_standalone_numbers(text): return STANDALONE_NUMBER_RE.sub(" ",text)

@preserve_missing
def normalize_whitespace(text): return " ".join(text.split())

LEXICAL_RE=re.compile(r"[^\W_]+(?:['’][^\W_]+)*",re.UNICODE)

def lexical_tokens(text, *, keep_case=False):
    return LEXICAL_RE.findall(text if keep_case else text.lower())

def light_input(text):
    # Shared benchmark view: leave case, punctuation, handles, URLs and numbers intact.
    for function in [unicode_nfkc,remove_html_tags,decode_entities,normalize_whitespace]:
        text=function(text)
    return text

def normalize_default(text):
    """Normalize model input while keeping numeric content and missing scalars."""
    for function in [unicode_nfkc, lowercase, remove_html_tags, decode_entities, remove_urls,
                     remove_mentions, remove_hashtags, conditional_symbols,
                     keep_numbers, normalize_whitespace]:
        text = function(text)
    return text


def remove_stopwords(tokens, stop_set):
    return [token for token in tokens if token not in stop_set]


def eligible_for_morphology(token):
    return token.isascii() and token.isalpha()


def load_text_morphology(data_dir):
    """Load the same fixed English resources for grouping and the model ablations."""
    import nltk
    from nltk.corpus import stopwords
    from nltk.stem import PorterStemmer, SnowballStemmer, WordNetLemmatizer

    directory = str(data_dir)
    if directory not in nltk.data.path:
        nltk.data.path.insert(0, directory)
    for name, probes in {
        "stopwords": ("corpora/stopwords/", "corpora/stopwords.zip"),
        "wordnet": ("corpora/wordnet/", "corpora/wordnet.zip"),
    }.items():
        for probe in probes:
            try:
                nltk.data.find(probe)
                break
            except LookupError:
                continue
        else:
            nltk.download(name, download_dir=directory, quiet=True, raise_on_error=True)

    @cache
    def porter(token):
        return porter_stemmer.stem(token) if eligible_for_morphology(token) else token

    @cache
    def snowball(token):
        return snowball_stemmer.stem(token) if eligible_for_morphology(token) else token

    @cache
    def wordnet(token):
        return lemmatizer.lemmatize(token, pos="n") if eligible_for_morphology(token) else token

    porter_stemmer = PorterStemmer(mode=PorterStemmer.NLTK_EXTENSIONS)
    snowball_stemmer = SnowballStemmer("english", ignore_stopwords=False)
    lemmatizer = WordNetLemmatizer()
    return frozenset(stopwords.words("english")), {
        "Porter": porter, "Snowball": snowball, "WordNet noun": wordnet,
    }
