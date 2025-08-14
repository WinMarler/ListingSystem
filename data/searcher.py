"""
搜索功能模块
实现Trie树数据结构，用于高效的字符串查找
"""

class TrieNode:
    """
    Trie树节点
    """
    def __init__(self):
        self.children = {}  # 子节点字典
        self.is_end = False  # 标记是否为终点
        self.data = None  # 存储关联数据

class Trie:
    """
    Trie树实现
    用于高效的字符串查找和匹配
    """
    def __init__(self):
        self.root = TrieNode()

    def insert(self, word, data):
        """
        向Trie树中插入单词和关联数据
        
        Args:
            word: 要插入的单词
            data: 与单词关联的数据
        """
        node = self.root
        for char in word.lower():
            if char not in node.children:
                node.children[char] = TrieNode()
            node = node.children[char]
        node.is_end = True
        node.data = data

    def search(self, word):
        """
        在Trie树中搜索单词
        
        Args:
            word: 要搜索的单词
            
        Returns:
            如果找到，返回关联数据；否则返回None
        """
        node = self.root
        for char in word.lower():
            if char not in node.children:
                return None
            node = node.children[char]
        if node.is_end:
            return node.data
        return None

    def get_words_with_prefix(self, prefix):
        """
        获取所有具有指定前缀的单词
        
        Args:
            prefix: 前缀字符串
            
        Returns:
            包含前缀的单词及其关联数据的列表
        """
        result = []
        node = self.root
        
        # 导航到前缀的最后一个字符
        for char in prefix.lower():
            if char not in node.children:
                return result
            node = node.children[char]
        
        # 递归收集所有单词
        self._collect_words(node, prefix, result)
        return result
    
    def _collect_words(self, node, prefix, result):
        """
        递归收集以特定节点为起点的所有单词
        
        Args:
            node: 当前节点
            prefix: 当前路径表示的前缀
            result: 收集结果的列表
        """
        if node.is_end:
            result.append((prefix, node.data))
        
        for char, child in node.children.items():
            self._collect_words(child, prefix + char, result) 