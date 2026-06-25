"""停用词模块 —— 提供常见英文停用词列表。"""


# 常见英文停用词集合
# 这些词在文本中频繁出现但通常不携带重要语义，
# 在词频分析时排除它们可以使结果更有意义。
_STOP_WORDS = {
    # 冠词
    "a", "an", "the",
    # 代词
    "i", "me", "my", "myself", "we", "us", "our", "ours",
    "ourselves", "you", "your", "yours", "yourself",
    "yourselves", "he", "him", "his", "himself", "she",
    "her", "hers", "herself", "it", "its", "itself",
    "they", "them", "their", "theirs", "themselves",
    # 指示/限定词
    "this", "that", "these", "those",
    # 动词（常见）
    "am", "is", "are", "was", "were", "be", "been",
    "being", "have", "has", "had", "having", "do",
    "does", "did", "doing", "will", "would", "shall",
    "should", "can", "could", "may", "might", "must",
    "need", "dare", "ought", "used",
    # 介词 & 连词
    "about", "above", "across", "after", "again",
    "against", "all", "along", "also", "although",
    "among", "and", "another", "any", "anybody",
    "anyone", "anything", "anywhere", "are", "around",
    "as", "at", "because", "before", "behind", "below",
    "beneath", "beside", "besides", "between", "beyond",
    "both", "but", "by",
    "down", "during",
    "each", "either", "else", "elsewhere", "enough",
    "even", "ever", "every", "everybody", "everyone",
    "everything", "everywhere", "except",
    "few", "for", "from", "further",
    "get", "gets", "got", "gotten", "getting",
    "here", "how",
    "if", "in", "into", "inside", "instead",
    "just",
    "least", "less", "let",
    "like", "likely",
    "many", "more", "most", "much",
    "neither", "never", "no", "nobody", "none",
    "nor", "not", "nothing", "now",
    "of", "off", "often", "on", "once", "one", "only",
    "or", "other", "others", "otherwise",
    "out", "outside", "over", "own",
    "per", "perhaps",
    "quite",
    "rather", "really",
    "same", "several", "so", "some", "somebody",
    "someone", "something", "somewhere", "still",
    "such",
    "than", "that", "the", "then", "there", "therefore",
    "these", "they", "this", "those", "though",
    "through", "throughout", "thus", "to", "together",
    "too", "toward", "towards",
    "under", "until", "up", "upon",
    "very",
    "was", "were", "what", "whatever", "when",
    "whenever", "where", "wherever", "whether",
    "which", "while", "who", "whoever", "whom",
    "whomever", "why",
    "yet",
}

# 额外可定制的停用词（用户可自行扩展）
EXTRA_STOP_WORDS: set = set()


def get_stop_words() -> set:
    """获取完整的停用词集合（默认 + 自定义）。"""
    return _STOP_WORDS | EXTRA_STOP_WORDS


def add_stop_words(words: list[str]) -> None:
    """向自定义停用词集中添加词语。"""
    EXTRA_STOP_WORDS.update(word.lower().strip() for word in words if word.strip())
