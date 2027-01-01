%%%
%%% QuizManager LaTeX Class,
%%% Nova de Hi, 2026
%%%
\ProvidesClass{quizmanager}[2026/02/17, version 1.1]

\LoadClass[a4paper,amsmath,draft]{oblivoir}

\usepackage{fapapersize}
\usefapapersize{210mm,297mm,\dimeval{15mm+1em},15mm,15mm,20mm}

\IfPackageLoadedTF{luatexko}{}{\usepackage[normalem]{ulem}}

\usepackage{kswdash,ksvqt}
\usepackage{tikz}
\usepackage{xcolor,ninecolors}
\usepackage{tabularray}
\usepackage{tzplot}
\usepackage{oblivoir-misc}
\usepackage[most]{tcolorbox}
\usepackage{graphicx}
\usepackage[export]{adjustbox}
\usepackage{tikzpagenodes}

%%% font settings
\ifx\ifXeTeX\ifLuaTeX\else
\setobmainfont[LibertinusSerif-](Regular.otf)(Bold.otf)(Italic.otf)
\setobsansfont[QTOptimum](.otf)(-Bold.otf)(-Italic.otf)
\setkomainfont(Noto Serif CJK KR)
\setkosansfont(Noto Sans CJK KR)
\setkomonofont(D2Coding)[Scale=.93]
\fi

% 셋째 선택 인자: "읽고"를 대신할 말(보고 등).
% passage 의 둘째 선택 인자: 지시문의 "글"을 대신할 말(시, 제시문 등). 조사는 자동.
\newcommand*\directivecomment[2]{\hspace*{-1em}※ 다음 #1\을 #2 물음에 답하시오.}

\ExplSyntaxOn

\NewDocumentCommand\print_directivecomment {mmm}
{
	\int_compare:nTF { #1 == 1}
	{
		\directivecomment{#2}{#3}
	}
	{
		\directivecomment{#2}{#3}~~[\int_eval:n {\value{question}+1} \~{} \int_eval:n {\value{question} + #1 } ]
	}
}

\newcounter{question}

\skip_new:N \interquestionskip
\skip_set:Nn \interquestionskip { 4\baselineskip plus \baselineskip minus .5\baselineskip}
\dim_new:N \selleftgap
\dim_set:Nn \selleftgap{1em}
\bool_new:N \g_nogap_bool

\NewDocumentCommand \nogaponce {} {
	\bool_gset_true:N \g_nogap_bool
}

\NewDocumentCommand \cancelnogap {} {
	\bool_gset_false:N \g_nogap_bool
}

\NewDocumentCommand \question {} {
	\refstepcounter{question}
	\int_compare:nTF { \value{question} == 1 }
	{
		\bool_gset_false:N \g_nogap_bool
	}
	{
		\bool_if:NTF \g_nogap_bool
		{
			\vskip1pt\relax
			\bool_gset_false:N \g_nogap_bool
		}
		{
			\vskip\interquestionskip\relax
		}
	}
	
	\noindent\llap{\makebox[1em][r]{\bfseries\large \thequestion.~}}
	\label{question:\thequestion}
}

\NewDocumentEnvironment { selections } {} {
	\vspace{-1.3\onelineskip}
	\noindent
	\bool_if:NTF \g_nogap_bool
	{
		\vspace{-\baselineskip}
		\bool_gset_false:N \g_nogap_bool
	}
	{
		\vspace{-1pt}
	}
	\begin{enumerate}[\hspace*{\selleftgap}\expandafter\@onum1]\oblivoirlist
}
{
	\end{enumerate}
}

\NewDocumentEnvironment { 보기 } {} 
{
	\begin{tcolorbox}[title={〈\:보~기\:〉},
		before~upper={\parindent1em},
		left~skip=0em,
		right~skip=.5em,
		coltitle=black!80,
		colback=white,
%		colbacktitle=blue5,
		colframe=gray,
        boxed~title~style={
            colframe=white,
            colback=white,
        	sharp~corners,
        },
        enhanced,
        arc=3pt,
        top=3mm,bottom=2.5mm,
        attach~boxed~title~to~top~center={yshift=-3mm},
	]
}
{
	\end{tcolorbox}
	\nogaponce
}

\NewDocumentEnvironment { passage } { !O{1} !O{글} !O{읽고} } 
{
	\vskip\interquestionskip\relax
	\print_directivecomment {#1} {#2} {#3}
	\nopagebreak\par
	\begin{tcolorbox}[enhanced,breakable,
		before~upper={\parindent1em\setlength{\leftmargini}{1em}},
		grow~to~left~by=1em,
		colback=gray9!30,
		colframe=olive5
	]
}
{
	\end{tcolorbox}
	\nogaponce
}

\cs_undefine:N \maketitle

\NewDocumentCommand \maketitle {} {
	\begin{tikzpicture}[remember~picture,overlay]
	\tzrectangle+([xshift=-2em]current~page~text~area.north~west)(\textwidth+3em,-2cm)
	\tzrectangle+([xshift=-2em]current~page~text~area.north~west)(7cm,-2cm)
	\tznode<2.75cm,-1cm>(current~page~text~area.north~west){\sffamily\bfseries\HUGE\@title}[c]
	\tznode<-7cm,-1cm>(current~page~text~area.north~east){\sffamily\large\@date}[l]
	\tznode<-1cm,-.6cm>(current~page~text~area.north~east){\sffamily\large 이름:~\uline{\phantom{2026년~12월~25일}}}[l]
	\tznode<-1cm,-1.4cm>(current~page~text~area.north~east){\sffamily\large 학번:~\uline{\phantom{2026년~12월~25일}}}[l]
	\end{tikzpicture}
	\thispagestyle{qmfirstpage}
	\null\vspace{2cm}
}

\ExplSyntaxOff

\parindent=0em
\columnsep=3em

\copypagestyle{quizmanager}{plain}

\makeevenfoot{quizmanager}{}{}{}
\makeoddhead{quizmanager}{
	\begin{tikzpicture}[remember picture,overlay]
	\tzrectangle+([xshift=-2em,yshift=-1em]current page text area.south west)(\textwidth+3em, \textheight+2em)
	\tzline+([xshift=.5\textwidth-.75em,yshift=-1em]current page text area.south west)(0pt, \textheight+2em)
	\end{tikzpicture}
}{}{}
\makeoddfoot{quizmanager}{}{\hspace*{-1.5em}\fbox{\thepage~/~\thelastpage}}{}

\copypagestyle{qmfirstpage}{plain}
\makeoddhead{qmfirstpage}{
	\begin{tikzpicture}[remember picture,overlay]
	\tzrectangle+([xshift=-2em,yshift=-1em]current page text area.south west)(\textwidth+3em, \textheight+1em)
	\tzline+([xshift=.5\textwidth-.75em,yshift=-1em]current page text area.south west)(0pt, \textheight-2cm+1em)
	\end{tikzpicture}
}{}{}
\makeoddfoot{qmfirstpage}{}{\hspace*{-1.5em}\fbox{\thepage~/~\thelastpage}}{}

\AtBeginDocument{\pagestyle{quizmanager}\sloppy}

\AtEndDocument{\vfill \hfill [끝]}

\allowdisplaybreaks
