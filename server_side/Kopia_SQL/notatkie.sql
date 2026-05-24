-- phpMyAdmin SQL Dump
-- version 5.2.3
-- https://www.phpmyadmin.net/
--
-- Host: localhost:3306
-- Generation Time: Maj 07, 2026 at 02:15 AM
-- Wersja serwera: 11.4.10-MariaDB
-- Wersja PHP: 8.3.30

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Baza danych: `srv110469_Katsme`
--

-- --------------------------------------------------------

--
-- Struktura tabeli dla tabeli `notatkie`
--

CREATE TABLE `notatkie` (
  `id` int(11) NOT NULL,
  `notebook_id` varchar(50) DEFAULT NULL,
  `parent_id` int(11) DEFAULT NULL,
  `title` varchar(255) NOT NULL,
  `type` varchar(50) DEFAULT 'note',
  `content` longtext DEFAULT NULL,
  `icon_base64` longtext DEFAULT NULL,
  `is_expanded` tinyint(1) DEFAULT 0,
  `created_at` timestamp NULL DEFAULT current_timestamp(),
  `updated_at` timestamp NULL DEFAULT current_timestamp() ON UPDATE current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Zrzut danych tabeli `notatkie`
--

INSERT INTO `notatkie` (`id`, `notebook_id`, `parent_id`, `title`, `type`, `content`, `icon_base64`, `is_expanded`, `created_at`, `updated_at`) VALUES
(2783, 'moj_glowny_notes', NULL, 'Szmalec', 'Lista Zakupów', '[[\"Internet\", \"90\", \"08.05.2026\", \"\"], [\"Telefon\", \"35\", \"05.05.2026\", \"\"], [\"asd\", \"\", \"\", \"\"], [\"\", \"\", \"\", \"\"]]', '', 0, '2026-05-07 00:05:03', '2026-05-07 00:05:03'),
(2784, 'moj_glowny_notes', NULL, 'test', 'Note', '<!DOCTYPE HTML PUBLIC \"-//W3C//DTD HTML 4.0//EN\" \"http://www.w3.org/TR/REC-html40/strict.dtd\">\n<html><head><meta name=\"qrichtext\" content=\"1\" /><meta charset=\"utf-8\" /><style type=\"text/css\">\np, li { white-space: pre-wrap; }\nhr { height: 1px; border-width: 0; }\nli.unchecked::marker { content: \"\\2610\"; }\nli.checked::marker { content: \"\\2612\"; }\n</style></head><body style=\" font-family:\'Segoe UI\'; font-size:12pt; font-weight:400; font-style:normal;\">\n<p align=\"center\" style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\">  kkkfkkkf<span style=\" font-weight:700; font-style:italic;\">kkkf</span><span style=\" font-weight:700; font-style:italic; color:#1418ff;\">kkk</span><span style=\" font-weight:700; font-style:italic;\">f</span></p>\n<p align=\"justify\" style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-weight:700; font-style:italic;\">                         </span><span style=\" font-weight:700; font-style:italic; text-decoration: underline;\">kkkf</span><span style=\" font-weight:700; font-style:italic; text-decoration: underline; color:#1418ff;\">kkk</span><span style=\" font-weight:700; font-style:italic; text-decoration: underline;\">f</span><span style=\" text-decoration: underline;\">kkkfkkkf</span><span style=\" font-weight:700; font-style:italic; text-decoration: underline;\">kkkf</span><span style=\" font-weight:700; font-style:italic; text-decoration: underline; color:#1418ff;\">kkk</span><span style=\" font-weight:700; font-style:italic; text-decoration: underline;\">f</span></p>\n<ol style=\"margin-top: 0px; margin-bottom: 0px; margin-left: 0px; margin-right: 0px; -qt-list-indent: 1;\">\n<li align=\"justify\" style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-weight:700; font-style:italic;\">   kkkf</span><span style=\" font-weight:700; font-style:italic; color:#1418ff;\">kkk</span><span style=\" font-weight:700; font-style:italic;\">f</span>kkkfdsf<span style=\" font-weight:700; font-style:italic;\">dsf</span><span style=\" font-weight:700; font-style:italic; color:#1418ff;\">kkk</span><span style=\" font-weight:700; font-style:italic;\">f</span></li>\n<li align=\"center\" style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-weight:700; font-style:italic;\">   kkkf</span><span style=\" font-weight:700; font-style:italic; color:#1418ff;\">kkk</span><span style=\" font-weight:700; font-style:italic;\">f</span>kkkfkkk<span style=\" text-decoration: line-through;\">f</span><span style=\" font-weight:700; font-style:italic; text-decoration: line-through;\">kkkf</span><span style=\" font-weight:700; font-style:italic; text-decoration: line-through; color:#1418ff;\">kkk</span><span style=\" font-weight:700; font-style:italic; text-decoration: line-through;\">f</span></li>\n<li style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-weight:700; font-style:italic;\">   kkkf</span><span style=\" font-weight:700; font-style:italic; color:#1418ff;\">kkk</span><span style=\" font-weight:700; font-style:italic;\">f</span>kkkfkkkf<span style=\" font-weight:700; font-style:italic;\">kkkf</span><span style=\" font-weight:700; font-style:italic; color:#1418ff;\">kkk</span><span style=\" font-weight:700; font-style:italic;\">f</span></li>\n<li align=\"justify\" style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-weight:700; font-style:italic;\">kkkf</span><span style=\" font-weight:700; font-style:italic; color:#1418ff;\">kkk</span><span style=\" font-weight:700; font-style:italic;\">f</span>kkkfkkkf<span style=\" font-weight:700; font-style:italic;\">kkkf</span><span style=\" font-weight:700; font-style:italic; color:#1418ff;\">kkk</span><span style=\" font-weight:700; font-style:italic;\">f</span></li></ol>\n<p align=\"justify\" style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-weight:700; font-style:italic;\">kkkf</span><span style=\" font-weight:700; font-style:italic; color:#1418ff;\">kkk</span><span style=\" font-weight:700; font-style:italic;\">fgg sdfsd dsfsd fftt sdf</span></p></body></html>', 'iVBORw0KGgoAAAANSUhEUgAAACAAAAARCAIAAAAzPjmrAAAACXBIWXMAAA7EAAAOxAGVKw4bAAAEE0lEQVQ4jW1Uy24cRRS9t6q6unu6J7ZnxvJMHIhJQsCgKKDIIlKQEI8dWwQrvoENf8Car2DBli3bKKBIoEiAkyhkEzlx/BpPZqanH/W4VSwqbjvAXXbduufcc041wn9KShkxQCGaRvuTyvNzn33y+YXhqKzr3+7dffT3NhGFfs551km0NpZcaHbOOee89wDA/zW92+2mSYScW+s454wxRBwO13/47vsPt24OBv0La8NvvviqYfKvh38AQGhwAHmWtf1h1P8ACCFWlpeIbKMseI8n9e2XX+/U+NPtO4fT5vft+7e3H358aeOX7T+1UYjIGGPIvPdZmgCydnoAwLMAeZ4LdNYjkXPOBYJCRDc3t+4/33eOOEMPiIixELYcjxcvnHOBNWOsk2UCQRmrtdZaK6W896cbMMY4IhNMKRPWDBQimZqqsuSkjEcrXc6YIW+dJ2eVrhDxlCxiHEcAGDwgIu+9OKsPojOWheOAgYjGmFkccXBvr68ImaxzePBkrzJggQcSrZ9E5Dxwhoyx1gze0pdSCs4MOX9yIdTyaxsJz1e76bVMLK0NErIjDs8b3792fXH0TDdNC8AYE0IIwch5IrLWOudYOIiiSEqZpAk7ESdcc86hkCiTGmO52k8i3j3XnRhyPvKT6fnhepZlnPM2nUQWAdsgAQBrkeM4lpFk/DRnQohOp7OZyjfXesuxOCwWDvG4KJ7t7Vviw9kuK2btazhNzhlXAEC0EjHGAEFGkiFrt359dS0uC7BOUbcpm2cPH3vww42rcaH0dLoSpzuAiCilREQhBOeRs5aI2gkiOBlyhuB6vR4ABJ/7/bUb1z968POPfFG+u9lLuz3w3hEtIyZ2fjS2E2NufvDpo8f3tNYMkQuOiE1ZGmNChF6azDkXQmRZlsSxECLL8ygSeXd1eeXSnV/ver04F0f1rFBKNU2zmM3nh4e6mNdKP1deUbqxccVSlaZpludWq6pplFLB4ZcAjLGAMRgMqmqxtNKzBo8n6mD/wJjSg+9zEOjBGL0o1aIAY5wx2rlDEvNitrd3TJaNRr1uni+KWdPouq6ttS+jFQSx1lZV5QEcUVVVh+O5UhWAjpPo4uV17Z0lr7QCBG3IGiIPBnG0vpZ1YktVVZVlab2j/mD17H/i9B2ET2VZpp1s/uI4aLi0lL2zeWl0YX38YjYrpqW2lbWFqmtr54Yu3rhx5erlo/G0mM8Zc4J7BKu1OTo60lq/kqIQYWNMWZZaa4YgI+FccuvWVhxL59xBTVImERlw5BmnKBobmU7q18/jtbfeWMynSi+cLcbH5Xw+b5omqP/KBu0SRGSJtDYRp9XhUMbpzpOd3d2nlUXicZx3KMrGDWpjJ8fj97bev3h542D/6WS8q7St67osy1b9UP8An/XcJRXfUS8AAAAASUVORK5CYII=', 1, '2026-05-07 00:05:03', '2026-05-07 00:05:03'),
(2785, 'moj_glowny_notes', 2784, '478', 'Note', '<!DOCTYPE HTML PUBLIC \"-//W3C//DTD HTML 4.0//EN\" \"http://www.w3.org/TR/REC-html40/strict.dtd\">\n<html><head><meta name=\"qrichtext\" content=\"1\" /><meta charset=\"utf-8\" /><style type=\"text/css\">\np, li { white-space: pre-wrap; }\nhr { height: 1px; border-width: 0; }\nli.unchecked::marker { content: \"\\2610\"; }\nli.checked::marker { content: \"\\2612\"; }\n</style></head><body style=\" font-family:\'Segoe UI\'; font-size:12pt; font-weight:400; font-style:normal;\">\n<p style=\"-qt-paragraph-type:empty; margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><br /></p></body></html>', 'iVBORw0KGgoAAAANSUhEUgAAABUAAAAgCAIAAABywqTfAAAACXBIWXMAAA7EAAAOxAGVKw4bAAAFgUlEQVQ4jYVVW2wUVRg+58x1Z/bS3Xbb0tICLRctBeQiYrAawUiEYGJiDN5ilPjkgw9GTXzQBzEx8cGoQSsmapAHEI2BUBGwVCktFUoLFHple93ubvcyuzOzc585x4fWQKHI93Ryzv/ly/fl//8DyALA+z79zPO8hZ7uBAILAF6/MfDF/gOXBtSOPjmWcFwXL1QGAAD03VeEEMHn+6b52yuj3Jamp6fygY6+wovbQwxN3V18tz5JpCRKrLVtu/N089EfPordOJfKgwt9hfvrx0bHPv9yf+vZNg9TTTv2bmx6XhD8uq7a2LsWs5vWEwjgwnxCyMDQ8PsffDg6No4x2dy0+9W9bysGIvnhsmhp37iRz5uO47HMnX4hIeR25/H49NXhjEnVUmxIljKruEFAvNMjYV1T6uvK9zyzIiiy9/QPIVxcU71k6fKspF348+clzsU1KyvbL9+sjxg2FHzK4PRQ//3yI8B1bLkg71wf2bJumRgseeeVJx1CS5m4D0o64e7HB8B2STYvt/TDWB64piHlZqYLrmlZLLEcDG73uzD/5qRMM4zpUoeO9870daZH+kQ7RVxVMqAyeQ3P59+ZJ8aExUq89zA20hU1Za1Xw7ph/dVxLOhjsmVrfXZ2fPB6fcPae/KlXDpzs7UmaK1/dDPHcbm8TGHw1p5dFCSXR6bCFXWj13v+j9/T2w9sg0LAdj0KWsvq64qajq2iwFK2ZQmBkF3ImLrGC+IC/jHGihdhAB4cGrkyNEZzPqyrmqYJojhZMHoHYwAhhqYzqcTC+oWiN5p0yxi2eyDWE0uajrd9XX04GErki18fbhkbGzvX1b1t0xrkr74rf0I0kxw7lxoaGRP8fkiw53lHj7X0XB+A2Dv028nJqSnTNEyhbtPOFzD25ukTQgoa6BlIn27ttCxLM52tDzWc7LoKCDjwyx9HTp3PFhSEEM+Lklsja24irdZUBub4BBDNAuNTmeYfT9ouJgRQEKyur21saOBDpZXhAENslxampuJDE3lZNY+cGn9wmZ8QAOGsPgHxRP6rg+2sz2+rqiD6ECj4ee61PbvF6jo7NYE4HrKCmpw42Db9z4yTkw2OCWqG4xcYAADSTbetawTRfElQZFlG5GnX1HKyIRsONjQIIWR5hJBnm4qFaIqSFa2hvnQmZ8zl19o12R/LLK4QCaAEQeRxTpULFaVitCwMCKbEEMTYM1QawUV+TNG0oqh/92R5bm6XoYHRrG6S5bURAiBCkCdKMiMBVkQUh2gOcQLxPEAw7w9uWwFZK27ZVl9Mxv8tXlRdWcqyHM9RgUDA87APmYl0ruvGTccyAISerliWCQD0XNsDcLy/FSFKVdXz1+TZQUSPbahaXLN4eMpaVB5iGNbVc0PTucF47vtDh9XkhKNK0NYdVSrKhY8PnlAswnGcqhZnJLuo2wAAeuki4fVnl5/tzozHC4Io6Km84XgMtL5r6UxlpJee2hyNlqVm0p/89PtQSrYdwvM+RVFYZPIcPdc/VWXsyzuqznSR44nxZF7zB4Ke51qGeaJ7uKs/FhK4VNHNKyohgBBACI5EIg8sCdAUutW/EMJ1KyPVpWzRIZZlsiwXiUYty5opOoNJGbG+8sqqQCBA01Qi1rmsprxpQwWEcN78hIPclsbo9spdk4pzpuPS8ESSomlACMvx5eHgI2tWbly1VFe06fC2xzdEaGruI7i1v23bKeYySn97bePDhGJyozfauy4LoXAinS0pr8SIjQp0WSgabNwaDXMcQyM0X59haBv5dAc3H/p11epGOZO8Nhpvu9iieVRFRbmcl9KZ7BtvvreBGaNWVVdVhO/Unz24trVz93MuQXJBci2jxM8vra5ECBmGkZWkd/cd2PHE2lnns/gXwNNFL4XE0TgAAAAASUVORK5CYII=', 1, '2026-05-07 00:05:03', '2026-05-07 00:05:03'),
(2786, 'moj_glowny_notes', 2785, 'hjkhjk', 'Note', '<!DOCTYPE HTML PUBLIC \"-//W3C//DTD HTML 4.0//EN\" \"http://www.w3.org/TR/REC-html40/strict.dtd\">\n<html><head><meta name=\"qrichtext\" content=\"1\" /><meta charset=\"utf-8\" /><style type=\"text/css\">\np, li { white-space: pre-wrap; }\nhr { height: 1px; border-width: 0; }\nli.unchecked::marker { content: \"\\2610\"; }\nli.checked::marker { content: \"\\2612\"; }\n</style></head><body style=\" font-family:\'Segoe UI\'; font-size:12pt; font-weight:400; font-style:normal;\">\n<p style=\"-qt-paragraph-type:empty; margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><br /></p></body></html>', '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', 0, '2026-05-07 00:05:03', '2026-05-07 00:05:03');

--
-- Indeksy dla zrzutów tabel
--

--
-- Indeksy dla tabeli `notatkie`
--
ALTER TABLE `notatkie`
  ADD PRIMARY KEY (`id`),
  ADD KEY `parent_id` (`parent_id`);

--
-- AUTO_INCREMENT dla zrzuconych tabel
--

--
-- AUTO_INCREMENT dla tabeli `notatkie`
--
ALTER TABLE `notatkie`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2787;

--
-- Ograniczenia dla zrzutów tabel
--

--
-- Ograniczenia dla tabeli `notatkie`
--
ALTER TABLE `notatkie`
  ADD CONSTRAINT `notatkie_ibfk_1` FOREIGN KEY (`parent_id`) REFERENCES `notatkie` (`id`) ON DELETE CASCADE;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
