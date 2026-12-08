import React from "react";
import {C, FONT} from "../theme";
import {Canvas, Edge, Node, useP} from "../kit/diagram";

export const ORG = {w: 1600, h: 1000};

// Where the BOSTON-RVCE centre sits in RVCE, and the people involved in this internship.
export const Org: React.FC<{bg?: string}> = ({bg}) => {
  const mou = useP(40, 14);
  return (
    <Canvas w={ORG.w} h={ORG.h} bg={bg}>
      <Node x={520} y={24} w={560} h={84} tone="ink" title="Rashtreeya Sikshana Samithi Trust" sub={["manages RV College of Engineering"]}
        titleSize={27} subSize={20} start={0} />
      <Node x={520} y={150} w={560} h={84} title="Principal" sub={["Dr. K. N. Subramanya"]} titleSize={27} subSize={21} start={6} />
      <Node x={520} y={276} w={560} h={70} title="Deans and Heads of Department" titleSize={26} start={10} />
      <Edge pts={[[800, 110], [800, 148]]} start={4} dur={8} />
      <Edge pts={[[800, 236], [800, 274]]} start={8} dur={8} />
      <Edge pts={[[800, 348], [800, 380], [370, 380], [370, 404]]} start={14} dur={12} />
      <Edge pts={[[800, 380], [1230, 380], [1230, 404]]} start={14} dur={12} />

      <Node x={90} y={406} w={560} h={90} tone="blue" title="Dept. of AI and Machine Learning" sub={["hosts the centre"]}
        titleSize={26} subSize={20} start={18} />
      <Node x={950} y={406} w={560} h={90} tone="wash" title="Dept. of Computer Science and Engg." sub={["the author's home department"]}
        titleSize={26} subSize={20} start={22} />
      <Edge pts={[[370, 498], [370, 538]]} start={26} dur={8} />

      <Node x={60} y={540} w={620} h={120} tone="yellow" title="BOSTON-RVCE Centre of Excellence"
        sub={["in AI Research and Business Solutions"]} titleSize={30} subSize={22} start={30} />
      <g opacity={mou}>
        <line x1={682} y1={600} x2={776} y2={600} stroke={C.ink2} strokeWidth={3} strokeDasharray="9 7" />
        <text x={729} y={588} fontFamily={FONT} fontSize={20} fontWeight={700} fill={C.ink2} textAnchor="middle">MoU</text>
      </g>
      <Node x={778} y={540} w={420} h={120} tone="ink" title="Boston India"
        sub={["Boston IT Solutions (India) Pvt. Ltd.", "Boston Training Academy: certification"]} titleSize={27} subSize={19} start={36} />
      <Node x={1240} y={540} w={300} h={120} tone="paper" title="Review panel"
        sub={["Guide: Prof. Mekhala V. Purohit", "Panel: Dr. Azra Nasreen"]} titleSize={26} subSize={18} start={40} />
      <Edge pts={[[1390, 498], [1390, 538]]} start={38} dur={8} />

      <Edge pts={[[370, 662], [370, 700], [160, 700], [160, 724]]} start={46} dur={10} />
      <Edge pts={[[370, 700], [520, 700], [520, 724]]} start={46} dur={10} />
      <Edge pts={[[370, 700], [900, 700], [900, 724]]} start={46} dur={12} />
      <Node x={30} y={726} w={330} h={110} tone="wash" title="Internship Co-ordinator" sub={["Dr. Somesh Nandi"]}
        titleSize={23} subSize={20} start={50} />
      <Node x={380} y={726} w={300} h={110} tone="wash" title="Program Co-ordinator" sub={["CS-AIML: Dr. Deepamala N"]}
        titleSize={23} subSize={19} start={54} />
      <Node x={700} y={726} w={420} h={110} tone="wash" title="Faculty mentors"
        sub={["Dr. K. Viswavardhan Reddy", "Dr. Narasimha Swamy"]} titleSize={23} subSize={19} start={58} />

      <Edge pts={[[195, 838], [195, 874]]} start={62} dur={8} />
      <Edge pts={[[910, 838], [910, 874]]} start={62} dur={8} />
      <Node x={30} y={876} w={1090} h={90} tone="ywash" title="Student interns, in project teams"
        sub={["from several departments; this project: Tarun R, CSE (phase 1 in a team of four)"]} titleSize={25} subSize={19} start={66} />
      <Edge pts={[[1390, 662], [1390, 921], [1122, 921]]} start={70} dur={14} label={["evaluates at", "Review 1 and 2"]}
        at={[1404, 790]} anchor="start" labelSize={19} />
    </Canvas>
  );
};
