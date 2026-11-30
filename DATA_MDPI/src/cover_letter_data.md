[[Date]]

Editorial Office, *Data* (MDPI)

Dear Editor,

We submit the manuscript "Reweighting or Augmenting? Two Routes for Bringing Teacher Knowledge into Data for Predicting Mathematics Achievement" for consideration as an Article in *Data*.

Small tabular datasets are common in education: a school or district may hold only a few hundred students with a dozen or more background variables, and a model trained on such data must estimate which variables matter from limited evidence. Teachers know which kinds of information matter for their students, but this knowledge rarely enters the data from which models learn. The manuscript compares two ways in which teachers' judgments of importance can be built into the data: reweighting the columns, which changes the representation of the data, and augmenting the rows with synthetic records, which enlarges it. Each route is tested against a matched control that applies the same data operation without the teachers' knowledge, in repeated nested cross-validation, using the weights given by Grade 6 mathematics teachers and the mathematics scores of <<n.students>> students in 11 primary schools in northern Thailand.

Reweighting by the teachers' weights reduced the RMSE of nearest-neighbour prediction by <<d.m2.pct>>, and the teachers' weights outperformed <<null.uni.share>> of random weightings; on the one of four unit tests whose school records did not show the anomalies found in the other three, the reduction was <<u4.d.m2.pct>> and not statistically reliable, and we report this alongside the main result. For an elastic net, which learns the relevance of variables from the data, neither route gave a reliable gain, and the comparison could not separate the two routes. We have tried to state these limits plainly, including the questions about the school records and the absence of school identifiers. We believe the manuscript fits the scope of *Data* because its subject is how knowledge from people should enter a dataset, as a transformation of features or as synthetic samples, and how to test whether it helps. The two data sources are described in detail. The student data are existing school records, used with the written permission of the school directors, and the manuscript reports their variables, coding, and the checks we made on them. The teacher survey is the data we collected for this study. The analysis scripts, the analysis plan, and the aggregated results are openly available at [[repository and DOI]]; the individual survey responses are not yet public, and [[state how and when they will be made available, as the ethics committee's decision permits]].

The manuscript is original, has not been published, and is not under consideration by another journal. All authors have approved the submission. The ethics review of both data sources, including the fact that the teacher survey was conducted before the committee's decision, is reported in Section 3.10, and the use of generative AI is declared in Section 3.10 and in the Acknowledgments. [[Competing interests, for example: The authors declare no conflicts of interest.]]

Yours sincerely,

Thanayut Changruenngam, on behalf of all authors

Faculty of Science and Technology, Chiang Rai Rajabhat University, Chiang Rai 57100, Thailand

thanayut.cha@crru.ac.th
