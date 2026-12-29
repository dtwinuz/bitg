// SPDX-FileCopyrightText: 2026 dtwinuz and bitg contributors
//
// SPDX-License-Identifier: MIT OR Apache-2.0

//! Zaxira yo'l uchun: dastur matnni TSF'ga bermasa (Telegram Desktop), bosilgan harflardan joriy so'zni yig'amiz.
//! Kursorning so'z ichidagi o'rni ham kuzatiladi: strelka, Home/End, Delete va Backspace bilan tuzatilgan so'z
//! yo'qolmaydi. Faqat o'zimiz ko'rgan harflar almashtiriladi — begona matnga tegilmaydi.

use bitg_core::{lang, token};

/// Bitta so'z uchun eng ko'p belgi: bundan uzun — noaniq.
const MAX: usize = 40;
/// Boshi ko'rilmagan so'z kamida shuncha harf bo'lsa va lug'atda butun turgan bo'lsa o'giriladi.
const MIN_ALONE: usize = 4;

#[derive(Debug, Default, Clone, Copy, PartialEq, Eq)]
enum Trust {
    /// So'z yozuvi noma'lum: tegilmaydi.
    #[default]
    No,
    /// Harflar aniq, lekin undan oldin yopishgan matn bo'lishi mumkin (kursor ko'chgan).
    Alone,
    /// So'z boshi ko'rilgan.
    Known,
}

#[derive(Debug, Default)]
pub struct Typed {
    word: Vec<char>,
    /// Kursor so'zning nechanchi harfidan keyin.
    pos: usize,
    trust: Trust,
    /// So'zdan keyin maydonda hech narsa yo'q (maydon bo'sh ekani ko'rilgan).
    tail_empty: bool,
    /// So'zdan oldin ham hech narsa yo'q.
    only: bool,
    /// Bitta probel bilan tugagan oldingi so'z: probel olib tashlansa, u yana joriy so'z bo'ladi.
    last: Option<Vec<char>>,
    /// Ishonch nega yo'qoldi (log uchun, matnsiz).
    why: &'static str,
}

impl Typed {
    fn reset(&mut self, trust: Trust, why: &'static str) {
        *self = Self {
            trust,
            why,
            ..Self::default()
        };
    }

    /// Fokus o'zgardi yoki qator tugadi: keyingi harf — yangi so'z boshi.
    pub fn boundary(&mut self) {
        self.reset(Trust::Known, "");
    }

    /// Dastur maydon bo'shligini aytdi: so'z boshi ham, undan keyin hech narsa yo'qligi ham aniq.
    pub fn field_empty(&mut self) {
        self.boundary();
        self.tail_empty = true;
        self.only = true;
    }

    /// Kursor noma'lum joyga ko'chdi (sichqoncha, yuqori/past strelka, Ctrl+...).
    pub fn moved(&mut self, why: &'static str) {
        self.reset(Trust::Alone, why);
    }

    /// Yozilgan narsa noma'lum (begona dastur belgisi, maxfiy maydon): so'z oxirigacha tegilmaydi.
    pub fn lost(&mut self, why: &'static str) {
        self.reset(Trust::No, why);
    }

    /// MAX dan uzun so'z baribir o'girilmaydi, shuning uchun ortiqcha belgilar xotirada saqlanmaydi
    /// (bo'sh joysiz uzun parol yoki kalit cheksiz to'planmasin).
    pub fn push(&mut self, c: char) {
        if self.word.len() >= MAX {
            self.trust = Trust::No;
            self.why = "word too long";
            return;
        }
        self.word.insert(self.pos, c);
        self.pos += 1;
    }

    pub fn backspace(&mut self) {
        if self.pos > 0 {
            self.pos -= 1;
            self.word.remove(self.pos);
        } else if let Some(mut prev) = self.last.take() {
            // so'zlar orasidagi probel ketdi — oldingi so'z davom etadi
            self.pos = prev.len();
            prev.append(&mut self.word);
            self.word = prev;
            if self.word.len() > MAX {
                self.lost("word too long");
            }
        } else if !self.only {
            self.moved("backspace past word start");
        }
    }

    pub fn delete(&mut self) {
        if self.pos < self.word.len() {
            self.word.remove(self.pos);
        } else if !self.tail_empty {
            self.moved("delete past word end");
        }
    }

    pub fn left(&mut self) {
        if self.pos > 0 {
            self.pos -= 1;
        } else if !self.only {
            self.moved("caret left the word");
        }
    }

    pub fn right(&mut self) {
        if self.pos < self.word.len() {
            self.pos += 1;
        } else if !self.tail_empty {
            self.moved("caret left the word");
        }
    }

    pub fn home(&mut self) {
        if self.only {
            self.pos = 0;
        } else {
            self.moved("Home");
        }
    }

    pub fn end(&mut self) {
        if self.tail_empty {
            self.pos = self.word.len();
        } else {
            self.moved("End");
        }
    }

    /// Oxirgi `finish` so'zni nega bermadi (bo'sh bo'lsa — sabab yo'q).
    pub fn why(&self) -> &'static str {
        if self.why.is_empty() {
            "no word start seen"
        } else {
            self.why
        }
    }

    pub fn len(&self) -> usize {
        self.word.len()
    }

    pub fn is_empty(&self) -> bool {
        self.word.is_empty()
    }

    /// Kursor oldidagi matn hozir yozilayotgan so'z bilan tugaydimi (kamida 2 harf): kontekst matnni
    /// haqiqatan beradi. Bir marta ko'rilgan eski matn (masalan qoralama) bunga mos kelmaydi.
    pub fn mirrored_in(&self, before: &[u16]) -> bool {
        if self.pos < 2 {
            return false;
        }
        let w: Vec<u16> = self.word[..self.pos]
            .iter()
            .collect::<String>()
            .encode_utf16()
            .collect();
        before.ends_with(&w)
    }

    fn usable(&self, w: &[char]) -> Option<String> {
        if w.is_empty() || w.len() > MAX || self.trust == Trust::No {
            return None;
        }
        let s: String = w.iter().collect();
        if self.trust == Trust::Alone {
            // Bo'lak bo'lishi mumkin ("mat" + "ch"): faqat o'zi butun o'zbekcha so'z bo'lsa.
            let core = token::split_edges(&s).core;
            if core.chars().count() < MIN_ALONE || lang::known(core) != (true, false) {
                return None;
            }
        }
        Some(s)
    }

    /// Butun so'z va kursordan keyingi harflar soni (holat o'zgarmaydi) — Enter'dan oldin o'girish uchun.
    pub fn peek(&self) -> Option<(String, usize)> {
        Some((self.usable(&self.word)?, self.word.len() - self.pos))
    }

    /// Probel bosildi: kursorgacha bo'lgan so'zni qaytaradi (ishonchli bo'lsa). Kursordan keyingi harflar —
    /// yangi so'z.
    pub fn finish(&mut self) -> Option<String> {
        let rest = self.word.split_off(self.pos);
        let done = std::mem::replace(&mut self.word, rest);
        let w = self.usable(&done);
        self.last = (self.trust == Trust::Known && !done.is_empty()).then_some(done);
        self.pos = 0;
        self.only = false;
        self.trust = Trust::Known;
        if w.is_some() {
            self.why = "";
        }
        w
    }

    /// Tugagan so'z o'girildi: maydonda endi `new` turibdi.
    pub fn replaced(&mut self, new: &str) {
        if self.last.is_some() {
            self.last = Some(new.chars().collect());
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn typed(s: &str) -> Typed {
        let mut t = Typed::default();
        t.boundary();
        s.chars().for_each(|c| t.push(c));
        t
    }

    #[test]
    fn collects_word_after_boundary() {
        let mut t = typed("choy");
        assert_eq!(t.finish().as_deref(), Some("choy"));
        "shahar".chars().for_each(|c| t.push(c));
        assert_eq!(t.finish().as_deref(), Some("shahar"));
    }

    #[test]
    fn backspace_edits_word() {
        let mut t = typed("chox");
        t.backspace();
        t.push('y');
        assert_eq!(t.finish().as_deref(), Some("choy"));
    }

    #[test]
    fn after_an_unknown_move_only_whole_words_count() {
        let mut t = typed("ch");
        t.lost("test");
        "choy".chars().for_each(|c| t.push(c));
        assert_eq!(t.finish(), None);

        // oldingi so'zga kirildi: bo'lak o'girilmaydi, butun so'z o'giriladi
        for (w, ok) in [
            ("ch", false),
            ("ish", false),
            ("shahar", true),
            ("match", false),
        ] {
            let mut t = typed("a");
            t.backspace();
            t.backspace();
            w.chars().for_each(|c| t.push(c));
            assert_eq!(t.finish().is_some(), ok, "{w}");
        }
        let mut t = typed("a");
        t.moved("mouse");
        "ch".chars().for_each(|c| t.push(c));
        assert_eq!(t.finish(), None);
        // keyingi so'z yana ishonchli
        "choy".chars().for_each(|c| t.push(c));
        assert_eq!(t.finish().as_deref(), Some("choy"));
    }

    fn put(t: &mut Typed, s: &str) {
        s.chars().for_each(|c| t.push(c));
    }

    #[test]
    fn word_edited_with_arrows_is_still_tracked() {
        let mut t = typed("shaar");
        t.left();
        t.left();
        put(&mut t, "h");
        assert_eq!(t.peek(), Some(("shahar".into(), 2)));
        t.right();
        t.right();
        assert_eq!(t.finish().as_deref(), Some("shahar"));

        let mut t = typed("choxy");
        t.left();
        t.left();
        t.delete();
        assert_eq!(t.peek(), Some(("choy".into(), 1)));
        // probel so'z ichida: chap qismi tugaydi, qolgani yangi so'z
        assert_eq!(t.finish().as_deref(), Some("cho"));
        assert_eq!(t.peek(), Some(("y".into(), 1)));
    }

    #[test]
    fn home_and_end_need_a_known_field() {
        let mut t = Typed::default();
        t.field_empty();
        put(&mut t, "hoy");
        t.home();
        t.left();
        t.backspace();
        put(&mut t, "c");
        t.end();
        t.right();
        t.delete();
        assert_eq!(t.finish().as_deref(), Some("choy"));
        // maydonda boshqa matn bo'lishi mumkin: End qayerga borgani noma'lum
        let mut t = typed("choy");
        t.left();
        t.end();
        assert!(t.is_empty());
        assert_eq!(t.finish(), None);
    }

    #[test]
    fn removing_the_space_continues_the_previous_word() {
        let mut t = typed("shahar");
        t.finish();
        t.backspace();
        put(&mut t, "cha");
        assert_eq!(t.finish().as_deref(), Some("shaharcha"));
        t.replaced("şaharça");
        t.backspace();
        put(&mut t, "sh");
        assert_eq!(t.finish().as_deref(), Some("şaharçash"));
    }

    #[test]
    fn mirrored_only_when_context_ends_with_typed_word() {
        let u = |s: &str| s.encode_utf16().collect::<Vec<u16>>();
        let t = typed("cho");
        assert!(t.mirrored_in(&u("Salom, cho")));
        // fokusda bir marta berilgan eski matn
        assert!(!t.mirrored_in(&u("Kecha yozgan xabarim")));
        // bitta harf tasodifan mos kelishi mumkin — yetarli emas
        assert!(!typed("m").mirrored_in(&u("xabarim")));
    }

    #[test]
    fn peek_does_not_end_the_word() {
        let mut t = typed("choy");
        assert_eq!(t.peek(), Some(("choy".into(), 0)));
        assert_eq!(t.finish().as_deref(), Some("choy"));
        let mut t = typed("ch");
        t.lost("test");
        "oy".chars().for_each(|c| t.push(c));
        assert_eq!(t.peek(), None);
    }

    #[test]
    fn nothing_before_first_boundary() {
        let mut t = Typed::default();
        "choy".chars().for_each(|c| t.push(c));
        assert_eq!(t.finish(), None);
        assert_eq!(t.why(), "no word start seen");
    }

    #[test]
    fn too_long_or_empty_word_is_not_returned() {
        let mut t = typed(&"a".repeat(MAX));
        assert_eq!(t.len(), MAX);
        t.push('b');
        assert_eq!(t.len(), MAX);
        assert_eq!(t.finish(), None);
        assert_eq!(t.why(), "word too long");
        assert!(t.is_empty());

        let mut t = typed("");
        assert_eq!(t.finish(), None);
        t.lost("mouse");
        assert_eq!(t.why(), "mouse");
        t.boundary();
        t.backspace();
        assert_eq!(t.why(), "backspace past word start");
    }
}
