import re
from ast import literal_eval

import pandas as pd


TOKEN_COLUMNS = (
    "title_token_list_pos", "title_token_noun", "docs_token_noun", "docs_token_list_pos",
)


def load_preprocessed(path):
    return pd.read_csv(path, encoding="utf-8-sig", keep_default_na=False,
                       converters={column: literal_eval for column in TOKEN_COLUMNS})


def preprocess(df, stopwords_path, news_stopwords_path):
    from kiwipiepy import Kiwi
    from tqdm.auto import tqdm

    df = df.copy()

    df['Title'] = df['Title'].apply(lambda x: re.sub(r"[^0-9a-zA-Zㄱ-ㅎㅏ-ㅣ가-힣 ]", '', str(x)))
    df['Docs'] = df['Docs'].apply(lambda x: re.sub(r"[^0-9a-zA-Zㄱ-ㅎㅏ-ㅣ가-힣 ]", '', str(x)))

    df = df[(df['Docs'].str.len() >= 10) & (~df['Docs'].str.isspace())].reset_index(drop=True)
    df = df[(df['Title'].str.len() >= 2) & (~df['Title'].str.isspace())].reset_index(drop=True)


    print("형태소 분석 및 명사/영어 추출 시작...")
    kiwi = Kiwi()

    title_token_list, title_token_noun = [], []
    docs_token_list, docs_token_noun = [], []

    for i in tqdm(range(len(df)), desc="형태소 분석"):
        title_tokens = kiwi.tokenize(str(df['Title'][i]))
        title_token_list.append([(t.form, t.tag) for t in title_tokens])
        title_token_noun.append([t.form for t in title_tokens if t.tag in ['NNG', 'NNP', 'SL'] and len(t.form) > 1])

        docs_tokens = kiwi.tokenize(str(df['Docs'][i]))
        docs_token_list.append([(t.form, t.tag) for t in docs_tokens])
        docs_token_noun.append([t.form for t in docs_tokens if t.tag in ['NNG', 'NNP', 'SL'] and len(t.form) > 1])

    st1 = stopwords_path.read_text(encoding="utf-8").splitlines()
    st2 = news_stopwords_path.read_text(encoding="utf-8-sig").splitlines()

    stw = []

    for i in range(0, len(st1)):
        stw.append(st1[i].rstrip('\n'))

    for i in range(0, len(st2)):
        stw.append(st2[i].rstrip('\n'))

    custom_stopwords = ['해외여행', '여행', '추천', '해외 여행' , '해외', '준비', '후기', '여행지','생각','고민','관련','가능','정도','처음','부탁','요즘',
                       '질문',' VS']
    stw.extend(custom_stopwords)

    print("불용어 필터링 중...")

    for word in stw:
        for i in range(0, len(title_token_noun)):
            while word in title_token_noun[i]:
                title_token_noun[i].remove(word)

    for word in stw:
        for i in range(0, len(docs_token_noun)):
            while word in docs_token_noun[i]:
                docs_token_noun[i].remove(word)

    df['title_token_list_pos'] = title_token_list
    df['title_token_noun'] = title_token_noun
    df['docs_token_noun'] = docs_token_noun
    df['docs_token_list_pos'] = docs_token_list
    return df
