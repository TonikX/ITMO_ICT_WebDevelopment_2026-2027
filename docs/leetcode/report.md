# LeetCode. Решение литкодов за просрочку ЛР2 и ЛР3

**Студент:** Мезенцев Богдан Геннадьевич

**Группа:** К3339

## Лабораторная работа № 2

### 58. Length of Last Word

[Условие задачи](https://leetcode.com/problems/length-of-last-word/)

```python
class Solution:
    def lengthOfLastWord(self, s: str) -> int:
        return len(s.split()[-1])
```

Метод `split()` разбивает строку на слова и пропускает лишние пробелы. Берём последнее слово по индексу -1 и возвращаем его длину.

![Результат отправки задачи № 58 на LeetCode](images/58.png)

### 9. Palindrome Number

[Условие задачи](https://leetcode.com/problems/palindrome-number/)

```python
class Solution:
    def isPalindrome(self, x: int) -> bool:
        digits = str(x)
        return digits == digits[::-1]
```

Переводим число в строку и сравниваем её с перевёрнутой копией. У отрицательного числа знак минус при развороте окажется в конце, поэтому сравнение вернёт False.

![Результат отправки задачи № 9 на LeetCode](images/9.png)

### 191. Number of 1 Bits

[Условие задачи](https://leetcode.com/problems/number-of-1-bits/)

```python
class Solution:
    def hammingWeight(self, n: int) -> int:
        return bin(n).count("1")
```

Получаем двоичную запись числа с помощью `bin()` и считаем единицы. Например, для числа 11 получаем `0b1011`, в котором три единицы.

![Результат отправки задачи № 191 на LeetCode](images/191.png)

### 242. Valid Anagram

[Условие задачи](https://leetcode.com/problems/valid-anagram/)

```python
class Solution:
    def isAnagram(self, s: str, t: str) -> bool:
        return sorted(s) == sorted(t)
```

Сортируем символы обеих строк. Если буквы и число их повторений совпадают, после сортировки получатся одинаковые списки.

![Результат отправки задачи № 242 на LeetCode](images/242.png)

## Лабораторная работа № 3

### 28. Find the Index of the First Occurrence in a String

[Условие задачи](https://leetcode.com/problems/find-the-index-of-the-first-occurrence-in-a-string/)

```python
class Solution:
    def strStr(self, haystack: str, needle: str) -> int:
        return haystack.find(needle)
```

Метод `find()` ищет подстроку `needle` в строке `haystack`. Он возвращает индекс начала первого совпадения или `-1`, если совпадений нет.

![Результат отправки задачи № 28 на LeetCode](images/28.png)

### 169. Majority Element

[Условие задачи](https://leetcode.com/problems/majority-element/)

```python
class Solution:
    def majorityElement(self, nums: list[int]) -> int:
        return sorted(nums)[len(nums) // 2]
```

По условию один элемент встречается больше чем в половине массива. После сортировки его копии стоят подряд и обязательно занимают среднюю позицию. Возвращаем элемент на этой позиции.

![Результат отправки задачи № 169 на LeetCode](images/169.png)

### 136. Single Number

[Условие задачи](https://leetcode.com/problems/single-number/)

```python
class Solution:
    def singleNumber(self, nums: list[int]) -> int:
        result = 0
        for num in nums:
            result ^= num
        return result
```

Применяем побитовое исключающее ИЛИ (`^`) ко всем числам. Одинаковые числа взаимно обнуляются, поскольку `x ^ x = 0`. Порядок чисел не влияет на результат, поэтому остаётся число без пары.

![Результат отправки задачи № 136 на LeetCode](images/136.png)
