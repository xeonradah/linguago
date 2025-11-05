CREATE DATABASE  IF NOT EXISTS `linguago` /*!40100 DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci */ /*!80016 DEFAULT ENCRYPTION='N' */;
USE `linguago`;
-- MySQL dump 10.13  Distrib 8.0.34, for Win64 (x86_64)
--
-- Host: localhost    Database: linguago
-- ------------------------------------------------------
-- Server version	8.0.34

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `lessons`
--

DROP TABLE IF EXISTS `lessons`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `lessons` (
  `id` int NOT NULL AUTO_INCREMENT,
  `level_id` int NOT NULL,
  `title` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `content_html` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `order_num` int NOT NULL,
  `audio_path` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `level_id` (`level_id`),
  CONSTRAINT `lessons_ibfk_1` FOREIGN KEY (`level_id`) REFERENCES `levels` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=9 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `lessons`
--

LOCK TABLES `lessons` WRITE;
/*!40000 ALTER TABLE `lessons` DISABLE KEYS */;
INSERT INTO `lessons` VALUES (2,1,'Example','<h2>Greetings</h2>\r\n<p>Learn basic greetings in Japanese that are used in daily life.</p>\r\n\r\n<h3>Common Greetings</h3>\r\n<ul>\r\n    <li><strong>おはようございます (Ohayou gozaimasu)</strong> - Good morning (polite)</li>\r\n    <li><strong>こんにちは (Konnichiwa)</strong> - Hello / Good afternoon</li>\r\n    <li><strong>こんばんは (Konbanwa)</strong> - Good evening</li>\r\n    <li><strong>おやすみなさい (Oyasuminasai)</strong> - Good night</li>\r\n    <li><strong>さようなら (Sayounara)</strong> - Goodbye</li>\r\n</ul>\r\n\r\n<p><strong>Note:</strong> “Konnichiwa” and “Konbanwa” are used depending on the time of day, while “Sayounara” is used when parting for a long time.</p>\r\n\r\n<hr>\r\n\r\n<h2>Understanding Essential Phrases</h2>\r\n<p>Learn how to greet people, thank them, and apologise politely in Japanese.</p>\r\n\r\n<h3>Basic Phrases</h3>\r\n<ul>\r\n    <li><strong>ありがとう (Arigatou)</strong> - Thank you (casual)</li>\r\n    <li><strong>ありがとうございます (Arigatou gozaimasu)</strong> - Thank you (polite)</li>\r\n    <li><strong>すみません (Sumimasen)</strong> - Excuse me / I’m sorry</li>\r\n    <li><strong>ごめんなさい (Gomen nasai)</strong> - I’m sorry (casual)</li>\r\n    <li><strong>どういたしまして (Dou itashimashite)</strong> - You’re welcome</li>\r\n</ul>\r\n\r\n<p><strong>Tip:</strong> “Sumimasen” can be used both for apologizing and for politely getting someone’s attention.</p>\r\n\r\n<hr>\r\n\r\n<h2>Learning Polite Expressions</h2>\r\n<p>Politeness is very important in Japanese culture. Use these phrases to speak respectfully.</p>\r\n\r\n<h3>Polite Expressions</h3>\r\n<ul>\r\n    <li><strong>お願いします (Onegaishimasu)</strong> - Please (used when requesting something)</li>\r\n    <li><strong>どうぞ (Douzo)</strong> - Please (when offering something)</li>\r\n    <li><strong>はい (Hai)</strong> - Yes</li>\r\n    <li><strong>いいえ (Iie)</strong> - No</li>\r\n    <li><strong>わかりました (Wakarimashita)</strong> - I understand / Understood</li>\r\n    <li><strong>わかりません (Wakarimasen)</strong> - I don’t understand</li>\r\n</ul>\r\n\r\n<p><strong>Note:</strong> Add “です (desu)” at the end of sentences to make them more polite.</p>\r\n\r\n<hr>\r\n\r\n<h2>Hiragana: あ (a), い (i), う (u), え (e), お (o)</h2>\r\n<p>Learn how to write and pronounce the first five hiragana characters.</p>\r\n\r\n<h3>First Five Hiragana</h3>\r\n<ul>\r\n    <li><strong>あ (a)</strong> - Pronounced “ah” as in “car”</li>\r\n    <li><strong>い (i)</strong> - Pronounced “ee” as in “see”</li>\r\n    <li><strong>う (u)</strong> - Pronounced “oo” as in “food”</li>\r\n    <li><strong>え (e)</strong> - Pronounced “eh” as in “bed”</li>\r\n    <li><strong>お (o)</strong> - Pronounced “oh” as in “go”</li>\r\n</ul>\r\n\r\n<p><strong>Practice:</strong> Try writing each character five times while saying its pronunciation aloud.</p>\r\n\r\n<hr>\r\n\r\n<h2>Developing Fluency</h2>\r\n<p>Practice greetings and expressions for different times of the day to build natural fluency.</p>\r\n\r\n<!-- ✅ Centered Practice Activity -->\r\n<div style=\"text-align: center; margin-top: 20px;\">\r\n    <h3>Practice Activity (Interactive)</h3>\r\n    <p>Type the correct Japanese greeting for the time of day shown below and click \"Check Answer\".</p>\r\n\r\n    <div id=\"practice-container\" style=\"padding: 1rem; border: 1px solid #ddd; border-radius: 10px; max-width: 500px; margin: 0 auto;\">\r\n        <p><strong>Time of day:</strong> <span id=\"time-label\">Morning</span></p>\r\n        <input type=\"text\" id=\"user-answer\" placeholder=\"Type your answer here...\" style=\"width: 100%; padding: 8px; margin-bottom: 8px;\">\r\n        <button onclick=\"checkAnswer()\" style=\"padding: 8px 16px; border: none; border-radius: 5px; background-color: #3b82f6; color: white;\">Check Answer</button>\r\n        <p id=\"feedback\" style=\"margin-top: 10px; font-weight: bold;\"></p>\r\n        <button onclick=\"nextQuestion()\" style=\"margin-top: 10px; padding: 8px 16px; border: none; border-radius: 5px; background-color: #10b981; color: white;\">Next</button>\r\n    </div>\r\n</div>\r\n\r\n<script>\r\n    const questions = [\r\n        { time: \"Morning\", answer: \"おはようございます\", alt: \"ohayou gozaimasu\" },\r\n        { time: \"Afternoon\", answer: \"こんにちは\", alt: \"konnichiwa\" },\r\n        { time: \"Evening\", answer: \"こんばんは\", alt: \"konbanwa\" },\r\n        { time: \"Night\", answer: \"おやすみなさい\", alt: \"oyasuminasai\" }\r\n    ];\r\n\r\n    let currentIndex = 0;\r\n\r\n    function checkAnswer() {\r\n        const userInput = document.getElementById(\"user-answer\").value.trim().toLowerCase();\r\n        const correct = questions[currentIndex].answer;\r\n        const alt = questions[currentIndex].alt;\r\n        const feedback = document.getElementById(\"feedback\");\r\n\r\n        if (userInput === correct || userInput === alt) {\r\n            feedback.textContent = \"✅ Correct! Great job!\";\r\n            feedback.style.color = \"green\";\r\n        } else {\r\n            feedback.textContent = `❌ Incorrect. The correct answer is: ${correct} (${alt})`;\r\n            feedback.style.color = \"red\";\r\n        }\r\n    }\r\n\r\n    function nextQuestion() {\r\n        currentIndex = (currentIndex + 1) % questions.length;\r\n        document.getElementById(\"time-label\").textContent = questions[currentIndex].time;\r\n        document.getElementById(\"user-answer\").value = \"\";\r\n        document.getElementById(\"feedback\").textContent = \"\";\r\n    }\r\n</script>\r\n\r\n',3,'','2025-10-03 03:58:56'),(3,2,'Numbers 1-10','\r\n            <h2>Japanese Numbers</h2>\r\n            <p>Learn to count from 1 to 10 in Japanese.</p>\r\n            \r\n            <h3>Numbers 1-10</h3>\r\n            <ul>\r\n                <li><strong>一 (ichi)</strong> - One</li>\r\n                <li><strong>二 (ni)</strong> - Two</li>\r\n                <li><strong>三 (san)</strong> - Three</li>\r\n                <li><strong>四 (shi/yon)</strong> - Four</li>\r\n                <li><strong>五 (go)</strong> - Five</li>\r\n                <li><strong>六 (roku)</strong> - Six</li>\r\n                <li><strong>七 (shichi/nana)</strong> - Seven</li>\r\n                <li><strong>八 (hachi)</strong> - Eight</li>\r\n                <li><strong>九 (kyuu)</strong> - Nine</li>\r\n                <li><strong>十 (juu)</strong> - Ten</li>\r\n            </ul>\r\n            \r\n            <p><strong>Note:</strong> The number 4 can be pronounced as either \"shi\" or \"yon\", and 7 as \"shichi\" or \"nana\".</p>\r\n        ',1,NULL,'2025-10-03 04:56:59'),(4,2,'Katakana Basics','            <h2>Introduction to Katakana</h2>\r\n            <p>Katakana (カタカナ) is primarily used for foreign words, names, and onomatopoeia.</p>\r\n            \r\n            <h3>The Five Vowels in Katakana</h3>\r\n            <ul>\r\n                <li><strong>ア (a)</strong> - pronounced like \"ah\"</li>\r\n                <li><strong>イ (i)</strong> - pronounced like \"ee\"</li>\r\n                <li><strong>ウ (u)</strong> - pronounced like \"oo\"</li>\r\n                <li><strong>エ (e)</strong> - pronounced like \"eh\"</li>\r\n                <li><strong>オ (o)</strong> - pronounced like \"oh\"</li>\r\n            </ul>\r\n            \r\n            <h3>Common Foreign Words</h3>\r\n            <ul>\r\n                <li><strong>コーヒー (koohii)</strong> - coffee</li>\r\n                <li><strong>テレビ (terebi)</strong> - television</li>\r\n                <li><strong>コンピューター (konpyuutaa)</strong> - computer</li>\r\n            </ul>\r\n        ',2,'','2025-10-03 05:01:04'),(5,3,'Basic Kanji','\r\n            <h2>Introduction to Kanji</h2>\r\n            <p>Kanji (漢字) are Chinese characters used in Japanese writing. There are thousands of kanji, but we\'ll start with basic ones.</p>\r\n            \r\n            <h3>Essential Kanji</h3>\r\n            <ul>\r\n                <li><strong>日 (hi/nichi)</strong> - sun, day</li>\r\n                <li><strong>月 (tsuki/getsu)</strong> - moon, month</li>\r\n                <li><strong>火 (hi/ka)</strong> - fire</li>\r\n                <li><strong>水 (mizu/sui)</strong> - water</li>\r\n                <li><strong>木 (ki/moku)</strong> - tree, wood</li>\r\n                <li><strong>金 (kin)</strong> - gold, money</li>\r\n                <li><strong>土 (tsuchi/do)</strong> - earth, soil</li>\r\n            </ul>\r\n            \r\n            <h3>Days of the Week</h3>\r\n            <p>These kanji are used to form the days of the week:</p>\r\n            <ul>\r\n                <li><strong>月曜日 (getsuyoubi)</strong> - Monday (moon day)</li>\r\n                <li><strong>火曜日 (kayoubi)</strong> - Tuesday (fire day)</li>\r\n                <li><strong>水曜日 (suiyoubi)</strong> - Wednesday (water day)</li>\r\n            </ul>\r\n        ',1,NULL,'2025-10-03 05:03:10'),(6,3,'Keigo - Polite Language','\r\n            <h2>Understanding Keigo</h2>\r\n            <p>Keigo (敬語) is the system of honorific and polite speech in Japanese. It\'s essential for formal situations and business.</p>\r\n            \r\n            <h3>Three Types of Keigo</h3>\r\n            <ul>\r\n                <li><strong>尊敬語 (Sonkeigo)</strong> - Respectful language (elevating others)</li>\r\n                <li><strong>謙譲語 (Kenjougo)</strong> - Humble language (lowering yourself)</li>\r\n                <li><strong>丁寧語 (Teineigo)</strong> - Polite language (general politeness)</li>\r\n            </ul>\r\n            \r\n            <h3>Common Transformations</h3>\r\n            <ul>\r\n                <li><strong>する (suru)</strong> → <strong>なさる (nasaru)</strong> [respectful]</li>\r\n                <li><strong>する (suru)</strong> → <strong>いたす (itasu)</strong> [humble]</li>\r\n                <li><strong>行く (iku)</strong> → <strong>いらっしゃる (irassharu)</strong> [respectful]</li>\r\n                <li><strong>行く (iku)</strong> → <strong>参る (mairu)</strong> [humble]</li>\r\n            </ul>\r\n        ',2,NULL,'2025-10-03 05:04:44'),(7,1,'Chapter 1: Introductions','<h2>Konnichiwa - Greetings</h2>\r\n<p>Learn how to greet people when meeting for the first time in Japanese.</p>\r\n\r\n<h3>Basic Greetings</h3>\r\n<ul>\r\n    <li><strong>こんにちは (Konnichiwa)</strong> - Hello / Good afternoon</li>\r\n    <li><strong>おはようございます (Ohayou gozaimasu)</strong> - Good morning (polite)</li>\r\n    <li><strong>こんばんは (Konbanwa)</strong> - Good evening</li>\r\n    <li><strong>はじめまして (Hajimemashite)</strong> - Nice to meet you</li>\r\n</ul>\r\n\r\n<p><strong>Note:</strong> \"Hajimemashite\" is used only the first time you meet someone.</p>\r\n\r\n<hr>\r\n\r\n<h2>Saying Your Name</h2>\r\n<p>Learn how to tell someone your name in Japanese.</p>\r\n\r\n<h3>Introducing Your Name</h3>\r\n<ul>\r\n    <li><strong>わたしの なまえは [Your Name] です。 (Watashi no namae wa [Your Name] desu.)</strong> - My name is [Your Name].</li>\r\n    <li><strong>[Your Name] と いいます。 ([Your Name] to iimasu.)</strong> - I am called [Your Name].</li>\r\n</ul>\r\n\r\n<p><strong>Example:</strong> わたしの なまえは マーク です。 (Watashi no namae wa Maaku desu.) - My name is Mark.</p>\r\n\r\n<hr>\r\n\r\n<h2>Introducing Yourself</h2>\r\n<p>Combine greetings and your name to introduce yourself properly in Japanese.</p>\r\n\r\n<h3>Full Self-Introduction</h3>\r\n<ul>\r\n    <li><strong>はじめまして。 (Hajimemashite.)</strong> - Nice to meet you.</li>\r\n    <li><strong>わたしの なまえは [Your Name] です。 (Watashi no namae wa [Your Name] desu.)</strong> - My name is [Your Name].</li>\r\n    <li><strong>よろしくおねがいします。 (Yoroshiku onegaishimasu.)</strong> - Please take care of me / Pleased to meet you.</li>\r\n</ul>\r\n\r\n<p><strong>Example:</strong><br>\r\nはじめまして。わたしの なまえは マーク です。よろしくおねがいします。<br>\r\n(Hajimemashite. Watashi no namae wa Maaku desu. Yoroshiku onegaishimasu.)</p>\r\n\r\n<hr>\r\n\r\n<h2>Developing Fluency</h2>\r\n<p>Practice introducing yourself naturally using the phrases you have learned.</p>\r\n\r\n',1,'','2025-10-07 14:18:19'),(8,1,'Chapter 2: Essentials','<h2>Greetings</h2>\r\n<p>Learn basic greetings in Japanese that are used in daily life.</p>\r\n\r\n<h3>Common Greetings</h3>\r\n<ul>\r\n    <li><strong>おはようございます (Ohayou gozaimasu)</strong> - Good morning (polite)</li>\r\n    <li><strong>こんにちは (Konnichiwa)</strong> - Hello / Good afternoon</li>\r\n    <li><strong>こんばんは (Konbanwa)</strong> - Good evening</li>\r\n    <li><strong>おやすみなさい (Oyasuminasai)</strong> - Good night</li>\r\n    <li><strong>さようなら (Sayounara)</strong> - Goodbye</li>\r\n</ul>\r\n\r\n<p><strong>Note:</strong> “Konnichiwa” and “Konbanwa” are used depending on the time of day, while “Sayounara” is used when parting for a long time.</p>\r\n\r\n<hr>\r\n\r\n<h2>Understanding Essential Phrases</h2>\r\n<p>Learn how to greet people, thank them, and apologise politely in Japanese.</p>\r\n\r\n<h3>Basic Phrases</h3>\r\n<ul>\r\n    <li><strong>ありがとう (Arigatou)</strong> - Thank you (casual)</li>\r\n    <li><strong>ありがとうございます (Arigatou gozaimasu)</strong> - Thank you (polite)</li>\r\n    <li><strong>すみません (Sumimasen)</strong> - Excuse me / I’m sorry</li>\r\n    <li><strong>ごめんなさい (Gomen nasai)</strong> - I’m sorry (casual)</li>\r\n    <li><strong>どういたしまして (Dou itashimashite)</strong> - You’re welcome</li>\r\n</ul>\r\n\r\n<p><strong>Tip:</strong> “Sumimasen” can be used both for apologizing and for politely getting someone’s attention.</p>\r\n\r\n<hr>\r\n\r\n<h2>Learning Polite Expressions</h2>\r\n<p>Politeness is very important in Japanese culture. Use these phrases to speak respectfully.</p>\r\n\r\n<h3>Polite Expressions</h3>\r\n<ul>\r\n    <li><strong>お願いします (Onegaishimasu)</strong> - Please (used when requesting something)</li>\r\n    <li><strong>どうぞ (Douzo)</strong> - Please (when offering something)</li>\r\n    <li><strong>はい (Hai)</strong> - Yes</li>\r\n    <li><strong>いいえ (Iie)</strong> - No</li>\r\n    <li><strong>わかりました (Wakarimashita)</strong> - I understand / Understood</li>\r\n    <li><strong>わかりません (Wakarimasen)</strong> - I don’t understand</li>\r\n</ul>\r\n\r\n<p><strong>Note:</strong> Add “です (desu)” at the end of sentences to make them more polite.</p>\r\n\r\n<hr>\r\n\r\n<h2>Hiragana: あ (a), い (i), う (u), え (e), お (o)</h2>\r\n<p>Learn how to write and pronounce the first five hiragana characters.</p>\r\n\r\n<h3>First Five Hiragana</h3>\r\n<ul>\r\n    <li><strong>あ (a)</strong> - Pronounced “ah” as in “car”</li>\r\n    <li><strong>い (i)</strong> - Pronounced “ee” as in “see”</li>\r\n    <li><strong>う (u)</strong> - Pronounced “oo” as in “food”</li>\r\n    <li><strong>え (e)</strong> - Pronounced “eh” as in “bed”</li>\r\n    <li><strong>お (o)</strong> - Pronounced “oh” as in “go”</li>\r\n</ul>\r\n\r\n<p><strong>Practice:</strong> Try writing each character five times while saying its pronunciation aloud.</p>\r\n\r\n<hr>\r\n\r\n<h2>Developing Fluency</h2>\r\n<p>Practice greetings and expressions for different times of the day to build natural fluency.</p>\r\n\r\n<!-- ✅ Centered Practice Activity -->\r\n<div style=\"text-align: center; margin-top: 20px;\">\r\n    <h3>Practice Activity (Interactive)</h3>\r\n    <p>Type the correct Japanese greeting for the time of day shown below and click \"Check Answer\".</p>\r\n\r\n    <div id=\"practice-container\" style=\"padding: 1rem; border: 1px solid #ddd; border-radius: 10px; max-width: 500px; margin: 0 auto;\">\r\n        <p><strong>Time of day:</strong> <span id=\"time-label\">Morning</span></p>\r\n        <input type=\"text\" id=\"user-answer\" placeholder=\"Type your answer here...\" style=\"width: 100%; padding: 8px; margin-bottom: 8px;\">\r\n        <button onclick=\"checkAnswer()\" style=\"padding: 8px 16px; border: none; border-radius: 5px; background-color: #3b82f6; color: white;\">Check Answer</button>\r\n        <p id=\"feedback\" style=\"margin-top: 10px; font-weight: bold;\"></p>\r\n        <button onclick=\"nextQuestion()\" style=\"margin-top: 10px; padding: 8px 16px; border: none; border-radius: 5px; background-color: #10b981; color: white;\">Next</button>\r\n    </div>\r\n</div>\r\n\r\n<script>\r\n    const questions = [\r\n        { time: \"Morning\", answer: \"おはようございます\", alt: \"ohayou gozaimasu\" },\r\n        { time: \"Afternoon\", answer: \"こんにちは\", alt: \"konnichiwa\" },\r\n        { time: \"Evening\", answer: \"こんばんは\", alt: \"konbanwa\" },\r\n        { time: \"Night\", answer: \"おやすみなさい\", alt: \"oyasuminasai\" }\r\n    ];\r\n\r\n    let currentIndex = 0;\r\n\r\n    function checkAnswer() {\r\n        const userInput = document.getElementById(\"user-answer\").value.trim().toLowerCase();\r\n        const correct = questions[currentIndex].answer;\r\n        const alt = questions[currentIndex].alt;\r\n        const feedback = document.getElementById(\"feedback\");\r\n\r\n        if (userInput === correct || userInput === alt) {\r\n            feedback.textContent = \"✅ Correct! Great job!\";\r\n            feedback.style.color = \"green\";\r\n        } else {\r\n            feedback.textContent = `❌ Incorrect. The correct answer is: ${correct} (${alt})`;\r\n            feedback.style.color = \"red\";\r\n        }\r\n    }\r\n\r\n    function nextQuestion() {\r\n        currentIndex = (currentIndex + 1) % questions.length;\r\n        document.getElementById(\"time-label\").textContent = questions[currentIndex].time;\r\n        document.getElementById(\"user-answer\").value = \"\";\r\n        document.getElementById(\"feedback\").textContent = \"\";\r\n    }\r\n</script>\r\n\r\n',2,'','2025-10-07 14:56:58');
/*!40000 ALTER TABLE `lessons` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `levels`
--

DROP TABLE IF EXISTS `levels`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `levels` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` enum('Beginner','Intermediate','Advanced') COLLATE utf8mb4_unicode_ci NOT NULL,
  `order_num` int NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `order_num` (`order_num`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `levels`
--

LOCK TABLES `levels` WRITE;
/*!40000 ALTER TABLE `levels` DISABLE KEYS */;
INSERT INTO `levels` VALUES (1,'Beginner',1),(2,'Intermediate',2),(3,'Advanced',3);
/*!40000 ALTER TABLE `levels` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `media`
--

DROP TABLE IF EXISTS `media`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `media` (
  `id` int NOT NULL AUTO_INCREMENT,
  `file_path` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `mime` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `type` enum('audio','image') COLLATE utf8mb4_unicode_ci NOT NULL,
  `uploaded_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `media`
--

LOCK TABLES `media` WRITE;
/*!40000 ALTER TABLE `media` DISABLE KEYS */;
/*!40000 ALTER TABLE `media` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `quizzes`
--

DROP TABLE IF EXISTS `quizzes`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `quizzes` (
  `id` int NOT NULL AUTO_INCREMENT,
  `lesson_id` int NOT NULL,
  `type` enum('mcq','fill','matching','typed') COLLATE utf8mb4_unicode_ci NOT NULL,
  `payload` json NOT NULL,
  `pass_score` int NOT NULL,
  PRIMARY KEY (`id`),
  KEY `lesson_id` (`lesson_id`),
  CONSTRAINT `quizzes_ibfk_1` FOREIGN KEY (`lesson_id`) REFERENCES `lessons` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=9 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `quizzes`
--

LOCK TABLES `quizzes` WRITE;
/*!40000 ALTER TABLE `quizzes` DISABLE KEYS */;
INSERT INTO `quizzes` VALUES (2,2,'matching','{\"type\": \"matching\", \"leftColumn\": [\"おはようございます (Ohayou gozaimasu)\", \"こんにちは (Konnichiwa)\", \"こんばんは (Konbanwa)\", \"おやすみなさい (Oyasuminasai)\", \"さようなら (Sayounara)\", \"ありがとう (Arigatou)\", \"ありがとうございます (Arigatou gozaimasu)\", \"すみません (Sumimasen)\", \"ごめんなさい (Gomen nasai)\", \"どういたしまして (Dou itashimashite)\"], \"rightColumn\": [\"Good morning\", \"Hello / Good afternoon\", \"Good evening\", \"Good night\", \"Goodbye\", \"Thank you (casual)\", \"Thank you (polite)\", \"Excuse me / I’m sorry\", \"I’m sorry (casual)\", \"You’re welcome\"]}',80),(3,3,'mcq','{\"questions\": [{\"answer\": \"san\", \"options\": [\"ni\", \"san\", \"shi\", \"go\"], \"question\": \"How do you say \\\"three\\\" in Japanese?\"}, {\"answer\": \"8\", \"options\": [\"6\", \"7\", \"8\", \"9\"], \"question\": \"What number is \\\"hachi\\\"?\"}, {\"answer\": \"juu\", \"options\": [\"kyuu\", \"juu\", \"roku\", \"hachi\"], \"question\": \"Which is the correct pronunciation for \\\"10\\\"?\"}]}',70),(4,4,'mcq','{\"questions\": [{\"answer\": \"Foreign words and names\", \"options\": [\"Native Japanese words\", \"Foreign words and names\", \"Formal writing\", \"Poetry\"], \"question\": \"What is Katakana primarily used for?\"}, {\"answer\": \"coffee\", \"options\": [\"coffee\", \"tea\", \"water\", \"juice\"], \"question\": \"What does コーヒー (koohii) mean?\"}]}',70),(5,5,'fill','{\"questions\": [{\"answer\": \"water\", \"question\": \"What does the kanji 水 mean?\"}, {\"answer\": \"sun\", \"question\": \"What does the kanji 日 represent?\"}]}',80),(6,6,'mcq','{\"questions\": [{\"answer\": \"Sonkeigo\", \"options\": [\"Sonkeigo\", \"Kenjougo\", \"Teineigo\", \"None\"], \"question\": \"Which type of Keigo elevates others?\"}, {\"answer\": \"itasu\", \"options\": [\"nasaru\", \"itasu\", \"irassharu\", \"mairu\"], \"question\": \"What is the humble form of する (suru)?\"}]}',100),(7,7,'mcq','{\"questions\": [{\"answer\": \"Hello / Good afternoon\", \"options\": [\"Good morning\", \"Hello / Good afternoon\", \"Good evening\", \"Nice to meet you\"], \"question\": \"What does こんにちは (Konnichiwa) mean?\"}, {\"answer\": \"Nice to meet you\", \"options\": [\"Goodbye\", \"Please\", \"Nice to meet you\", \"Thank you\"], \"question\": \"What does はじめまして (Hajimemashite) mean?\"}, {\"answer\": \"わたしの なまえは [Your Name] です。\", \"options\": [\"わたしの なまえは [Your Name] です。\", \"あなたの なまえは [Your Name] です。\", \"[Your Name] は わたし です。\", \"[Your Name] です。\"], \"question\": \"How do you say \'My name is [Your Name]\' in Japanese?\"}, {\"answer\": \"Please take care of me / Pleased to meet you\", \"options\": [\"Good night\", \"Please take care of me / Pleased to meet you\", \"See you later\", \"Thank you very much\"], \"question\": \"What is the meaning of よろしくおねがいします (Yoroshiku onegaishimasu)?\"}, {\"answer\": \"はじめまして (Hajimemashite)\", \"options\": [\"こんにちは (Konnichiwa)\", \"こんばんは (Konbanwa)\", \"はじめまして (Hajimemashite)\", \"おはようございます (Ohayou gozaimasu)\"], \"question\": \"Which phrase is used only when meeting someone for the first time?\"}, {\"answer\": \"Good morning\", \"options\": [\"Good evening\", \"Good morning\", \"Good afternoon\", \"Hello\"], \"question\": \"What does おはようございます (Ohayou gozaimasu) mean?\"}, {\"answer\": \"Good evening\", \"options\": [\"Good morning\", \"Good afternoon\", \"Good evening\", \"Goodbye\"], \"question\": \"What does こんばんは (Konbanwa) mean?\"}, {\"answer\": \"はじめまして。わたしの なまえは [Your Name] です。よろしくおねがいします。\", \"options\": [\"こんにちは。わたしの なまえは [Your Name] です。\", \"はじめまして。わたしの なまえは [Your Name] です。よろしくおねがいします。\", \"こんばんは。[Your Name] です。\", \"おはようございます。[Your Name] です。\"], \"question\": \"Which of the following is a full self-introduction?\"}, {\"answer\": \"My name is\", \"options\": [\"Your name is\", \"My name is\", \"His name is\", \"Our name is\"], \"question\": \"What does わたしの なまえは mean in English?\"}, {\"answer\": \"よろしくおねがいします (Yoroshiku onegaishimasu)\", \"options\": [\"こんにちは (Konnichiwa)\", \"よろしくおねがいします (Yoroshiku onegaishimasu)\", \"おはようございます (Ohayou gozaimasu)\", \"ありがとう (Arigatou)\"], \"question\": \"What should you say after introducing yourself to be polite?\"}]}',70),(8,8,'mcq','{\"questions\": [{\"answer\": \"Good morning\", \"options\": [\"Good morning\", \"Good afternoon\", \"Good evening\", \"Goodbye\"], \"question\": \"What does おはようございます (Ohayou gozaimasu) mean?\"}, {\"answer\": \"Hello / Good afternoon\", \"options\": [\"Good morning\", \"Hello / Good afternoon\", \"Good evening\", \"Good night\"], \"question\": \"What does こんにちは (Konnichiwa) mean?\"}, {\"answer\": \"Good evening\", \"options\": [\"Good night\", \"Good evening\", \"Goodbye\", \"Good morning\"], \"question\": \"What does こんばんは (Konbanwa) mean?\"}, {\"answer\": \"Good night\", \"options\": [\"Good morning\", \"Good afternoon\", \"Good night\", \"Hello\"], \"question\": \"What does おやすみなさい (Oyasuminasai) mean?\"}, {\"answer\": \"Goodbye\", \"options\": [\"Goodbye\", \"Please\", \"Good evening\", \"You\'re welcome\"], \"question\": \"What does さようなら (Sayounara) mean?\"}, {\"answer\": \"Thank you (casual)\", \"options\": [\"Thank you (casual)\", \"Sorry\", \"Excuse me\", \"Good morning\"], \"question\": \"What does ありがとう (Arigatou) mean?\"}, {\"answer\": \"Thank you (polite)\", \"options\": [\"Thank you (polite)\", \"You’re welcome\", \"Please\", \"Sorry\"], \"question\": \"What does ありがとうございます (Arigatou gozaimasu) mean?\"}, {\"answer\": \"Excuse me / I’m sorry\", \"options\": [\"Excuse me / I’m sorry\", \"Goodbye\", \"Please\", \"Yes\"], \"question\": \"What does すみません (Sumimasen) mean?\"}, {\"answer\": \"I’m sorry (casual)\", \"options\": [\"I’m sorry (casual)\", \"Thank you\", \"Please\", \"I understand\"], \"question\": \"What does ごめんなさい (Gomen nasai) mean?\"}, {\"answer\": \"You’re welcome\", \"options\": [\"You’re welcome\", \"Please\", \"Thank you\", \"Excuse me\"], \"question\": \"What does どういたしまして (Dou itashimashite) mean?\"}, {\"answer\": \"Please (when requesting something)\", \"options\": [\"Please (when requesting something)\", \"Please (when offering something)\", \"Thank you\", \"Goodbye\"], \"question\": \"What does おねがいします (Onegaishimasu) mean?\"}, {\"answer\": \"Please (when offering something)\", \"options\": [\"Please (when offering something)\", \"Excuse me\", \"Thank you\", \"Good night\"], \"question\": \"What does どうぞ (Douzo) mean?\"}, {\"answer\": \"Yes\", \"options\": [\"Yes\", \"No\", \"Maybe\", \"Excuse me\"], \"question\": \"What does はい (Hai) mean?\"}, {\"answer\": \"No\", \"options\": [\"No\", \"Yes\", \"Thank you\", \"Sorry\"], \"question\": \"What does いいえ (Iie) mean?\"}, {\"answer\": \"I understand / Understood\", \"options\": [\"I understand / Understood\", \"I don’t understand\", \"Please\", \"Goodbye\"], \"question\": \"What does わかりました (Wakarimashita) mean?\"}, {\"answer\": \"I don’t understand\", \"options\": [\"I don’t understand\", \"I understand\", \"Thank you\", \"Please\"], \"question\": \"What does わかりません (Wakarimasen) mean?\"}, {\"answer\": \"ah\", \"options\": [\"ah\", \"ee\", \"oo\", \"eh\"], \"question\": \"What sound does あ (a) make?\"}, {\"answer\": \"ee\", \"options\": [\"ee\", \"oh\", \"ah\", \"oo\"], \"question\": \"What sound does い (i) make?\"}, {\"answer\": \"oo\", \"options\": [\"oo\", \"eh\", \"ah\", \"oh\"], \"question\": \"What sound does う (u) make?\"}, {\"answer\": \"eh\", \"options\": [\"eh\", \"ah\", \"oo\", \"ee\"], \"question\": \"What sound does え (e) make?\"}, {\"answer\": \"oh\", \"options\": [\"oh\", \"ee\", \"ah\", \"oo\"], \"question\": \"What sound does お (o) make?\"}, {\"answer\": \"すみません (Sumimasen)\", \"options\": [\"すみません (Sumimasen)\", \"ありがとう (Arigatou)\", \"どうぞ (Douzo)\", \"わかりました (Wakarimashita)\"], \"question\": \"Which phrase can be used both to apologize and to get someone’s attention?\"}, {\"answer\": \"です (desu)\", \"options\": [\"です (desu)\", \"ます (masu)\", \"はい (hai)\", \"どうぞ (douzo)\"], \"question\": \"Which phrase is polite to add at the end of sentences?\"}, {\"answer\": \"どうぞ (Douzo)\", \"options\": [\"どうぞ (Douzo)\", \"おねがいします (Onegaishimasu)\", \"ありがとう (Arigatou)\", \"わかりました (Wakarimashita)\"], \"question\": \"Which of the following means \'Please\' when offering something?\"}, {\"answer\": \"おねがいします (Onegaishimasu)\", \"options\": [\"おねがいします (Onegaishimasu)\", \"どうぞ (Douzo)\", \"すみません (Sumimasen)\", \"ありがとうございます (Arigatou gozaimasu)\"], \"question\": \"Which of the following means \'Please\' when requesting something?\"}]}',50);
/*!40000 ALTER TABLE `quizzes` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `user_level_progress`
--

DROP TABLE IF EXISTS `user_level_progress`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `user_level_progress` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `level_id` int NOT NULL,
  `completed` tinyint(1) DEFAULT '0',
  `completed_at` timestamp NULL DEFAULT NULL,
  `certificate_path` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `unique_level_progress` (`user_id`,`level_id`),
  KEY `level_id` (`level_id`),
  CONSTRAINT `user_level_progress_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
  CONSTRAINT `user_level_progress_ibfk_2` FOREIGN KEY (`level_id`) REFERENCES `levels` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `user_level_progress`
--

LOCK TABLES `user_level_progress` WRITE;
/*!40000 ALTER TABLE `user_level_progress` DISABLE KEYS */;
/*!40000 ALTER TABLE `user_level_progress` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `user_progress`
--

DROP TABLE IF EXISTS `user_progress`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `user_progress` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `lesson_id` int NOT NULL,
  `completed` tinyint(1) DEFAULT '0',
  `score` int DEFAULT '0',
  `attempted_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `quiz_id` int DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `unique_progress` (`user_id`,`lesson_id`),
  KEY `lesson_id` (`lesson_id`),
  KEY `quiz_id` (`quiz_id`),
  CONSTRAINT `user_progress_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
  CONSTRAINT `user_progress_ibfk_2` FOREIGN KEY (`lesson_id`) REFERENCES `lessons` (`id`) ON DELETE CASCADE,
  CONSTRAINT `user_progress_ibfk_3` FOREIGN KEY (`quiz_id`) REFERENCES `quizzes` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `user_progress`
--

LOCK TABLES `user_progress` WRITE;
/*!40000 ALTER TABLE `user_progress` DISABLE KEYS */;
/*!40000 ALTER TABLE `user_progress` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `users`
--

DROP TABLE IF EXISTS `users`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `users` (
  `id` int NOT NULL AUTO_INCREMENT,
  `username` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `email` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `password_hash` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `is_admin` tinyint(1) DEFAULT '0',
  `theme` enum('light','dark') COLLATE utf8mb4_unicode_ci DEFAULT 'light',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `google_id` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `username` (`username`),
  UNIQUE KEY `email` (`email`),
  UNIQUE KEY `google_id` (`google_id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `users`
--

LOCK TABLES `users` WRITE;
/*!40000 ALTER TABLE `users` DISABLE KEYS */;
INSERT INTO `users` VALUES (1,'admin','admin@linguago.com','scrypt:32768:8:1$jsGZL0dmVKCVjUdS$05b236037b1a5126dc69762e97603330c3ab7bd36d6f28bf7b8a63f5eb04673743a57af07bda8e2a56ddaf34c614e83cfa973b0370fb1cefdb5831e4dd0426e0',1,'light','2025-10-03 03:58:49',NULL);
/*!40000 ALTER TABLE `users` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Dumping events for database 'linguago'
--

--
-- Dumping routines for database 'linguago'
--
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2025-11-04 23:14:59
