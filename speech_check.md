\# JeevSanket — Voice Accuracy Check (D8)



\*\*Testing date:\*\* 29 November 2026  

\*\*Test phrases:\*\* 15  

\*\*Languages:\*\* English, Hindi and Kannada  

\*\*Environment:\*\* Quiet  

\*\*Testing status:\*\* Initial validation completed; further testing required



\## 1. Objective



Evaluate browser-based speech recognition against predefined livestock-health symptom phrases in English, Hindi and Kannada.



This is a preliminary recognition check, not a validation of the complete JeevSanket voice-intake and backend pipeline.



\## 2. Results



| Language | Phrases | Average phrase-level word accuracy |

|---|---:|---:|

| English | 5 | 94.9% |

| Hindi | 5 | 96.0% |

| Kannada | 5 | 93.3% |

| \*\*Overall\*\* | \*\*15\*\* | \*\*94.7%\*\* |



\*Accuracy values are averages of the phrase-level percentages recorded during this test. They are not production accuracy estimates.\*



\## 3. Recognition errors observed



| Phrase | Language | Expected | Recognised |

|---|---|---|---|

| 2 | English | is weak | his weak |

| 4 | English | udder | other |

| 9 | Hindi | थन | थान |

| 12 | Kannada | ನಿಶಕ್ತವಾಗಿದೆ | ನಿಶಬ್ದ ವಾಗಿದೆ |

| 14 | Kannada | ಊತವಿದೆ | ಉದ್ದವಿದೆ |



Phrases 12 and 14 were initially marked Correct in the test sheet, but their transcripts differ from the expected phrases. They should be treated as partially correct.



\## 4. Five phrases requiring review



1\. English — "The animal has a high fever and is weak."

2\. English — "The cow has swelling near its udder."

3\. Hindi — "गाय के थन के पास सूजन है।"

4\. Kannada — "ನನ್ನ ಹಸುವಿಗೆ ಜ್ವರ ಬಂದಿದೆ ಮತ್ತು ಅದು ನಿಶಕ್ತವಾಗಿದೆ."

5\. Kannada — "ಹಸುವಿನ ಕೆಚ್ಚಲಿನ ಹತ್ತಿರ ಊತವಿದೆ."



These phrases contain potentially important symptom-related recognition errors and should be prioritised for review.



\## 5. Testing method and limitations



\- English and Hindi phrases were tested using browser speech recognition.

\- Kannada phrases were tested using an online text-to-speech audio source.

\- All tests were conducted in a quiet environment.

\- Five phrases were tested per language.

\- No high-noise or moderate-noise testing was completed.

\- Natural human-spoken Kannada validation is still pending.

\- This test does not establish end-to-end accuracy of JeevSanket's backend extraction, symptom classification or triage logic.



\## 6. Recommendations for Kavya



1\. Review the five phrases listed above.

2\. Investigate confusion between livestock-health terms and similar-sounding words.

3\. Validate Kannada using recordings from native speakers.

4\. Repeat testing under moderate and high background noise.

5\. Compare recognised text with the actual symptom extraction and triage output.

6\. Preserve the original transcript for auditability and do not silently correct recognition errors.



\## 7. Conclusion



The preliminary test produced an average phrase-level word accuracy of 94.7% across the three languages. This is an encouraging initial result, but the sample size and controlled testing conditions are insufficient to claim greater than 90% real-world ANPR-style or production-grade voice accuracy.



Further human-speech, noise-condition and end-to-end validation is required before accepting the voice module.



