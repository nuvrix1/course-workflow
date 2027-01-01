/*
 * Copyright (c) 2026 Abstract Linear Algebra contributors
 * Software distributed under the MIT license. See LICENSE.txt.
 * Original models, illustrations and exercises under CC BY 4.0.
 * See CREDITS.txt for attribution and the content license.
 */
// One live model per unit. Number pairs are real Cartesian coordinates.
(() => {
    "use strict";
    const host = document.querySelector("[data-model-unit]");
    if (!host) return;
    const unit = Number(host.dataset.modelUnit);
    if (!Number.isInteger(unit) || unit < 1 || unit > 10) return;
    const blue="#244fb3", green="#00672d", orange="#ac300a", grey="#505050", ink="#101010";
    const fmt=x=>String(+x.toFixed(3)).replace("-","−");
    const pair=p=>"("+p.map(fmt).join(", ")+")";
    const scaled=([x,y],t)=>[x*t,y*t];
    const add=([x,y],[a,b])=>[x+a,y+b];
    const rot=([x,y],a)=>[Math.cos(a)*x-Math.sin(a)*y,Math.sin(a)*x+Math.cos(a)*y];
    const range=(n,f)=>Array.from({length:n},(_,i)=>f(i));
    const Z=[0,0], rad=Math.PI/180;
    function text(x,y,value,fill=ink,size=17) {
        const family = String(value).includes(" ") ? "Nunito, Arial, sans-serif" :
            "Georgia, serif";
        const face = /^([a-z]|p\(x\)|e[₁-₉])$/.test(value) ? "italic" : "normal";
        return `<text x="${x}" y="${y}" font-family="${family}" font-style="${face}" font-size="${size}" text-anchor="middle" fill="${fill}">${value}</text>`;
    }
    const segment=([x,y],[u,v],color,w=3,dash="")=>'<line x1="'+x+'" y1="'+y+'" x2="'+u+'" y2="'+v+'" stroke="'+color+'" stroke-width="'+w+'" stroke-dasharray="'+dash+'"/>';
    const polygon=(p,c,fill)=>'<polygon points="'+p.map(x=>x.join(",")).join(" ")+'" stroke="'+c+'" stroke-width="2.4" fill="'+fill+'"/>';
    function graph(size,labels=["x","y"],offset=Z) {
        const s=128/size;
        const at=([x,y])=>[210+s*(x-offset[0]),161-s*(y-offset[1])];
        const grid=range(2*size+1,i=>i-size);
        const c=at(Z);
        let image="";
        const line=(a,b,color=grey,width=2.2,dash="")=>{image+=segment(at(a),at(b),color,width,dash)};
        function dot(p,color,r=5) {
            const [cx,cy]=at(p);
            image+='<circle cx="'+cx+'" cy="'+cy+'" r="'+r+'" fill="'+color+'" stroke="white" stroke-width="1.2"/>';
        }
        function arrow(a,b,color,width=3.2,dash="") {
            const p=at(a),q=at(b);
            const diff=add(p,scaled(q,-1));
            const length=Math.hypot(...diff);
            if(length<1)return dot(b,color);
            const delta=scaled(diff,Math.min(12/length,.55));
            image+=segment(p,add(q,scaled(delta,.72)),color,width,dash);
            image+=polygon([q,add(q,rot(delta,.37)),add(q,rot(delta,-.37))],color,color);
        }
        for(const k of grid){
            const [x,y]=at([k+offset[0],k+offset[1]]);
            image+=segment([x,26],[x,296],"#dce3e5",1)+segment([53,y],[367,y],"#dce3e5",1);
            if(k!==-offset[0] && !(k%Math.ceil(size/4)))image+=text(x,316,fmt(k+offset[0]),grey,15);
            if(k!==-offset[1] && !(k%Math.ceil(size/4)))image+=text(36,y+5,fmt(k+offset[1]),grey,15);
        }
        image+=segment([53,c[1]],[367,c[1]],ink,1.25)+segment([c[0],26],[c[0],296],ink,1.25);
        image+=text(390,c[1]+5,labels[0],ink,17)+text(c[0],19,labels[1],ink,17)+text(36,c[1]+5,0,grey,15)+text(c[0],316,0,grey,15);
        image+='<g clip-path="url(#plot-window)">';
        return {line,arrow,dot,
            trace(f,color,width=2.2,dash=""){
                const pts=range(181,i=>at(f(i/180)).join(",")).join(" ");
                image+='<polyline fill="none" stroke="'+color+'" stroke-width="'+width+'" points="'+pts+'" stroke-dasharray="'+dash+'"/>';
            },
            area(pts){ image+=polygon(pts.map(at),green,"#ddf2dd"); },
            finish:(...readings)=>[image+"</g>",readings]
        };
    }
    const chains=[[4,2],[3,3],[3,2,1],[2,2,2]];
    const examples = {
        1:["Intersection of two lines",
            "Keep x + y = 3 fixed. For ax + y = b, find settings that give exactly one, no or infinitely many solutions.",
            [["Coefficient a",0,3,1,2],["Right side b",1,5,1,4]],
            ([a,b])=>{
                const g=graph(5,["x","y"],[1,2]);
                g.line([-9,12],[10,-7],blue,4);
                g.line([-9,b+9*a],[10,b-10*a],green,3,"7 4");
                const x=a===1 ? null : (b-3)/(a-1);
                if(a!==1)g.dot([x,3-x],orange,6);
                return g.finish([blue,"x + y = 3"],[green,(a===0 ? "y" : a===1 ? "x + y" : fmt(a)+"x + y")+" = "+b],[ink,a!==1?"One solution "+pair([x,3-x]):b===3?"Same line. Every (t, 3 − t) works.":"Parallel lines. Subtraction gives 0 = "+fmt(b-3)+"."]);
            }],
        2:["Multiplication by a complex number",
            "Follow z = 2 + i. Vary the real and imaginary parts of w to find the multipliers that double z or turn it by a right angle.",
            [["Real part of w",-2,2,1,0],["Imaginary part of w",-2,2,1,1]],
            ([a,b])=>{
                const g=graph(6,["Re","Im"]);
                const p=[2*a-b,a+2*b];
                g.arrow(Z,[2,1],blue);
                g.arrow(Z,p,green,3,"6 3");
                return g.finish([blue,"z = 2 + i"],[green,"wz = "+fmt(p[0])+(p[1]<0?" − ":" + ")+Math.abs(p[1])+"i"],[ink,"Length multiplier |w| ≈ "+fmt(Math.hypot(a,b))]);
            }],
        3:["Span of a pair of vectors",
            "Combine u = (1, 1) with v = (1, k). Try to reach (2, 0). Which choice of k makes that impossible, even if the coefficients are unrestricted?",
            [["Slope k",-1,1,1,-1],["Coefficient a",-3,3,1,1],["Coefficient b",-3,3,1,0]],
            ([k,a,b])=>{
                const g=graph(6);
                const u=[a,a],v=[b,k*b],p=add(u,v);
                g.line([-6,-6],[6,6],blue,1.6,"6 4");
                g.line([-6,-6*k],[6,6*k],green,1.6,"2 4");
                g.arrow(Z,u,blue);g.arrow(u,p,green);
                g.dot([2,0],grey,7);g.dot(p,orange);
                return g.finish([blue,"au = "+pair(u)],[green,"bv = "+pair(v)],[orange,"au + bv = "+pair(p)],[ink,k===1?"The span is the line y = x.":"The two independent directions span the plane."]);
            }],
        4:["Two readings of a quadratic",
            "Take p(x) = 1 + c(x² − 1). Can the readings at −1 and 1 determine c? Try a third reading at zero.",
            [["Coefficient c",-2,2,.25,1]],
            ([c])=>{
                const g=graph(3,["x","p(x)"],[0,1]);
                g.line([-5,1],[5,1],blue,3,"6 4");
                g.trace(t=>{const x=7*t-3.5;return [x,1+c*(x*x-1)]},green);
                for(const x of [-1,1])g.dot([x,1],blue);
                g.dot([0,1-c],orange);
                return g.finish([blue,"p(−1) = p(1) = 1"],[green,"p(x) = "+fmt(1-c)+(c<0?" − ":" + ")+fmt(Math.abs(c))+"x²"],[orange,"p(0) = "+fmt(1-c)]);
            }],
        5:["Image of a square under a linear map",
            "The columns of T are (1, 0) and (a, b). Track the unit square. When does an entire line of inputs give the same image?",
            [["Shear a",-2,2,.5,1],["Vertical scale b",-2,2,.5,1]],
            ([a,b])=>{
                const g=graph(3);
                g.area([Z,[1,0],[1+a,b],[a,b]]);
                g.arrow(Z,[1,0],blue);g.arrow(Z,[a,b],green,3,"6 3");
                return g.finish([blue,"Te₁ = (1, 0)"],[green,"Te₂ = "+pair([a,b])],[ink,b===0?"Rank 1. The kernel is spanned by "+pair([-a,1])+".":"Rank 2. From the output (u, v) recover y = v/b and x = u − ay."]);
            }],
        6:["One vector in different bases",
            "The vector (2, 1) stays fixed. Move the first basis direction b₁ = (1, k), keeping b₂ = (0, 1). Find a basis where the second coefficient vanishes.",
            [["Slope k",-2,2,.25,1]],
            ([k])=>{
                const g=graph(4);
                g.line([-5,-5*k],[5,5*k],grey,1.5,"6 4");
                g.arrow(Z,[2,2*k],blue);g.arrow([2,2*k],[2,1],green);
                g.arrow(Z,[2,1],orange,3,"5 3");
                return g.finish([blue,"2b₁ = "+pair([2,2*k])],[green,"(1 − 2k)b₂ = "+pair([0,1-2*k])],[orange,"Standard coordinates (2, 1)"],[ink,"Coordinates in B "+pair([2,1-2*k])]);
            }],
        7:["Eigenvectors and invariant lines",
            "Find every direction v for which Tv stays on the same line. Compare a diagonal map, a shear and a quarter turn.",
            [["Operator",["T(x, y) = (2x, y)","T(x, y) = (x + y, y)","T(x, y) = (−y, x)"]],["Angle in degrees",0,180,5,45]],
            ([k,t])=>{
                const g=graph(2);
                const [x,y]=rot([1,0],rad*t),v=[x,y],p=[[2*x,y],[x+y,y],[-y,x]][k];
                g.line(scaled(v,-3.4),scaled(v,3.4),grey,2,"5 4");
                g.arrow(Z,p,green,5);g.arrow(Z,v,blue,3,"7 3");
                const on=Math.abs(x*p[1]-y*p[0])<1e-8;
                return g.finish([blue,"v ≈ "+pair(v)],[green,"Tv ≈ "+pair(p)],[ink,on?"Invariant line, eigenvalue "+fmt(x*p[0]+y*p[1])+".":"The image leaves the line."]);
            }],
        8:["Projection and the shortest residual",
            "Approximate v = (2, 1) by a point tu on the line through u = (1, 1). Move t until the residual is perpendicular to u.",
            [["Coefficient t",-1,3,.25,.5]],
            ([t])=>{
                const g=graph(3);
                g.line([-4,-4],[4,4],grey,2,"5 4");
                g.arrow(Z,[2,1],blue);g.arrow(Z,[t,t],green);
                g.arrow([t,t],[2,1],orange);
                if(t===1.5){
                    g.line([1.35,1.35],[1.5,1.2],ink,2);
                    g.line([1.5,1.2],[1.65,1.35],ink,2);
                }
                return g.finish([blue,"v = (2, 1)"],[green,"tu = "+pair([t,t])],[orange,"r = v − tu = "+pair([2-t,1-t])],[ink,"⟨r, u⟩ = "+fmt(3-2*t)+"    ‖r‖ ≈ "+fmt(Math.hypot(2-t,1-t))]);
            }],
        9:["Singular directions of a map",
            "Stretch a unit vector by 3 horizontally and by s vertically, then rotate the image 30°. Find the largest and smallest output lengths. Set s to zero to see the change in rank.",
            [["Input angle in degrees",0,360,5,45],["Vertical scale s",0,3,.25,1]],
            ([t,s])=>{
                const g=graph(3),unit=a=>rot([1,0],a),T=([x,y])=>rot([3*x,s*y],rad*30);
                g.trace(a=>unit(2*Math.PI*a),blue,2,"5 3");
                g.trace(a=>T(unit(2*Math.PI*a)),green,2);
                const x=unit(rad*t),y=T(x);
                g.arrow(Z,x,blue);g.arrow(Z,y,green);
                return g.finish([blue,"Input v ≈ "+pair(x)],[green,"Tv ≈ "+pair(y)],[ink,"‖Tv‖ ≈ "+fmt(Math.hypot(...y))+"    Rank "+(s===0?1:2)]);
            }],
        10:["Powers of a nilpotent operator",
            "Within each chain, N sends a vector one place to the left and kills the first. Increase the power k. Which chain lengths can you reconstruct from the changes in nullity?",
            [["Block sizes",["4 + 2","3 + 3","3 + 2 + 1","2 + 2 + 2"]],["Power k",0,4,1,1]],
            ([choice,k])=>{
                const blocks=chains[choice];
                let image="",n=1;
                const digit="₀₁₂₃₄₅₆";
                blocks.forEach((len,i)=>{
                    const y=43+i*82;
                    for(let j=0;j<len;j++){
                        const x=76+88*j;
                        const color=j<k?orange:blue;
                        image+='<rect x="'+(x-28)+'" y="'+(y-20)+'" width="56" height="40" fill="'+(j<k?"#fce4d9":"#dfeff9")+'" stroke="'+color+'"/>';
                        image+=text(x,y+6,"e"+digit[n+j],color,22);
                        image+=text(x,y+42,j<k?"0":"e"+digit[n+j-k],ink,19);
                        if(j)image+=text(x-44,y+5,"←",grey,21);
                    }
                    n+=len;
                });
                const d=blocks.reduce((a,b)=>a+Math.min(k,b),0);
                image+=text(210,292,"Image of each vector under power "+k,ink,16);
                return [image,[[orange,"Nullity "+d],[blue,"Rank "+(6-d)],[ink,k?"Increase in nullity "+blocks.filter(x=>x>=k).length+" = number of chains of length at least "+k+".":"Power zero is the identity."]]];
            }]
    };
    // Each second case asks for a property of the current model. It reads
    // the same full-precision parameters as the graph and has no grade.
    const solution=text=>({solved:true,text});
    const challenges={
        1:["Make (2, 1) the only solution. Can two different settings do this?",([a,b])=>{
            if (2*a+1!==b) return "The point solves the fixed equation. Substituting in the other one gives "+(2*a+1)+" on the left and "+b+" on the right.";
            if (a===1) return "Both lines pass through (2, 1), but they coincide. Change the slope and keep the point on the second line.";
            return solution("The slopes differ and 2a + 1 = b. The two available pairs (a, b) are (0, 1) and (2, 5). Why does (1, 3) fail uniqueness?");
        }],
        2:["Turn the product wz into a positive real number. Keep both parts of w integral.",([a,b])=>{
            if (a+2*b!==0) return "The imaginary component is "+fmt(a+2*b)+". Use a + 2b = 0 to cancel it.";
            if (2*a-b<=0) return "The imaginary part vanishes. The real part is "+fmt(2*a-b)+". Which side of the origin contains positive numbers?";
            return solution("The multiplier 2 − i is the conjugate of 2 + i. The imaginary parts cancel and the product is 2² + 1² = 5.");
        }],
        3:["Move the sum to (0, 2). Then find a different slope k that also works.",([k,a,b])=>{
            if (k===1) return "Both directions lie on y = x. Does the new target lie there?";
            if (a+b!==0) return "The first component is "+fmt(a+b)+". How must a and b be related to cancel it?";
            if (a+k*b!==2) return "The horizontal components cancel. The height is now a(1 − k) = "+fmt(a+k*b)+".";
            return solution("With b = −a the height is a(1 − k). Both k = 0 and k = −1 work, with different values of a.");
        }],
        4:["Keep both end readings at one and make the reading at zero equal 5/2.",([c])=>{
            if (c!==-1.5) return "At zero the squared term vanishes, leaving 1 − c = "+fmt(1-c)+". Compare this with 2.5.";
            return solution("The choice c = −3/2 gives p(x) = (5 − 3x²)/2. The reading at zero separates this polynomial from every other one in the family.");
        }],
        5:["Choose the columns so that T sends (1, 2) to zero.",([a,b])=>{
            if (b!==0) return "The second component is 2b = "+fmt(2*b)+". How can the image lose its height?";
            if (1+2*a!==0) return "The image lies on the horizontal axis. The horizontal component of T(1, 2) is 1 + 2a = "+fmt(1+2*a)+".";
            return solution("The second column is −1/2 times the first. Each multiple of (1, 2) is in the kernel, which has dimension one because the image is a line.");
        }],
        6:["Keep (2, 1) fixed. Make its two coordinates in B equal.",([k])=>{
            if (k!==-.5) return "The first coordinate must be 2 because b₂ is vertical. The second is now "+fmt(1-2*k)+". Set 1 − 2k equal to the first.";
            return solution("At k = −1/2 the two contributions are (2, −1) and (0, 2). The vector has coordinates (2, 2) in B and (2, 1) in the standard basis.");
        }],
        7:["Find a map that fixes v but moves a perpendicular vector off the perpendicular line.",([map,angle])=>{
            if (map===2) return "A quarter turn moves every unit vector to a perpendicular vector. Which available map can fix a direction?";
            if (!map && angle===90) return "This map fixes the vertical unit vector. Its perpendicular line is horizontal and the map preserves that line too.";
            if (!map || angle%180) return "Compare v with Tv. A fixed vector needs eigenvalue one. Being on the same line is only part of the test.";
            return solution("The shear fixes every horizontal vector. Its image of (0, 1) is (1, 1), so the vertical line is not invariant.");
        }],
        8:["Move past the closest point in the direction of u until ⟨r, u⟩ = −1. Compare the squared length with its minimum.",([t])=>{
            if (t!==2) return "The dot product 3 − 2t is "+fmt(3-2*t)+". "+(t<=1.5?"The new residual must have a component opposite u.":"A step of 1/4 in t changes this product by −1/2.");
            return solution("At t = 2 the squared length is 1. At t = 3/2 it is 1/2. The extra distance along the line contributes (1/2)²‖u‖² = 1/2 to the square.");
        }],
        9:["Make the largest output length twice the smallest for unit inputs. Put v in a minimizing direction.",([angle,s])=>{
            if (s===0) return "A vertical input now goes to zero. No finite multiple of that length can reach the horizontal stretch.";
            if (s!==1.5) return "The final rotation preserves length. Compare the two axis stretches, 3 and "+fmt(s)+".";
            if (angle%180!==90) return "The stretch ratio is two. Which input avoids the stronger horizontal stretch entirely?";
            return solution("Both vertical unit vectors have output length 1.5. The squared length 9x² + 2.25y² for x² + y² = 1 is smallest exactly when x = 0.");
        }],
        10:["Find block sizes and a positive power k with rank one and an increase of two in nullity at that step.",([choice,k])=>{
            if (k===0) return "The zeroth power keeps all six vectors. A positive step is needed to measure a change.";
            const blocks=chains[choice];
            const rank=blocks.reduce((s,n)=>s+Math.max(0,n-k),0);
            const increase=blocks.filter(n=>n>=k).length;
            if (increase!==2) return "Chains of length at least k add "+increase+" to the nullity. Exactly two must lose a surviving vector.";
            if (rank!==1) return "Two chains lose a vector, but the remaining images span a space of dimension "+rank+". You need just one nonzero image.";
            return solution("With lengths 3, 2, 1, the second power leaves one nonzero image. Nullity increases from 3 to 5 because two chains reach the second step.");
        }]
    };
    mount();
    // Notes stack several slides before these two sections. Resolve model links
    // after the player has restored its active slide.
    function followModelLink() {
        if (location.hash !== "#explore" && location.hash !== "#row-operations") return;
        requestAnimationFrame(() => {
            const target=document.getElementById(location.hash.slice(1));
            if (!target || !host.contains(target)) return;
            target.tabIndex=-1;
            target.focus({preventScroll:true});
            target.scrollIntoView({block:"start"});
        });
    }
    addEventListener("hashchange",followModelLink);
    addEventListener("DOMContentLoaded",followModelLink);

    function mount() {
        const [title,prompt,params,render]=examples[unit];
        host.innerHTML='<section id="explore"><div class="tabline"><h2></h2></div><p></p><div class="explore-body"><div><button type="button" class="enlarge-plot" aria-haspopup="dialog"></button></div><div class="plot-controls"></div></div></section>';
        host.querySelector("h2").textContent=title;
        host.querySelector("p").textContent=prompt;
        const box=host.querySelector(".plot-controls");
        const plot=host.querySelector(".enlarge-plot");
        const info=document.createElement("div");
        info.className="plot-values";
        const controls=params.map(([name,a,b,step,start])=>{
            const label=document.createElement("label");
            label.textContent=name+" ";
            const el=document.createElement(Array.isArray(a)?"select":"input");
            const current=document.createElement("b");
            el.setAttribute("aria-label",name);
            if(Array.isArray(a))a.forEach((value,i)=>el.add(new Option(value,String(i))));
            else Object.assign(el,{type:"range",min:a,max:b,step,value:start});
            el.addEventListener("input",refresh);
            label.append(current,el);
            box.append(label);
            return {el,current};
        });
        const [question,assess]=challenges[unit];
        const challenge=document.createElement("details");
        challenge.className="model-task";
        challenge.innerHTML='<summary>Try another case</summary><p></p><button type="button">Check settings</button><div class="hint-explanation"></div>';
        challenge.querySelector("p").textContent=question;
        const response=challenge.querySelector(".hint-explanation");
        challenge.querySelector("button").addEventListener("click",()=>{
            const result=assess(controls.map(({el})=>Number(el.value)));
            response.textContent=result.text ?? result;
            response.setAttribute("data-matched",String(!!result.solved));
        });
        box.append(info,challenge);
        let enlarged, description;
        function copyGraph() {
            if (!enlarged) return;
            enlarged.setAttribute("aria-label",description);
            enlarged.innerHTML=plot.innerHTML.replaceAll("plot-window","plot-window-full");
        }
        function refresh(){
            response.textContent="";
            response.removeAttribute("data-matched");
            const [art,readings]=render(controls.map(({el,current})=>{
                if(el.type==="range")current.textContent=fmt(Number(el.value));
                return Number(el.value);
            }));
            description=title+". "+readings.map(x=>x[1]).join(". ");
            plot.setAttribute("aria-label","Enlarge plot. "+description);
            plot.innerHTML='<svg viewBox="0 0 420 332" aria-hidden="true"><defs><clipPath id="plot-window"><rect x="51" y="24" width="318" height="274"/></clipPath></defs>'+art+'</svg>';
            copyGraph();
            info.replaceChildren();
            for(const [color,line] of readings){
                const p=document.createElement("div");
                p.style.color=color;p.textContent=line;
                info.append(p);
            }
        }
        plot.addEventListener("click",()=>{
            const dialog=document.createElement("dialog");
            dialog.className="model-dialog";
            dialog.setAttribute("aria-label",title);
            const close=document.createElement("button");
            close.textContent="Close";
            close.type="button";
            close.onclick=()=>dialog.close();
            const display=document.createElement("div");
            display.className="large-plot";
            enlarged=document.createElement("div");
            enlarged.className="pan-plot";
            enlarged.tabIndex=0;
            enlarged.setAttribute("role","img");
            copyGraph();
            // Move the real controls, keeping the original panel's place while
            // the dialog is open. Both views now share a single set of values.
            const space=document.createElement("div");
            space.className="plot-controls";
            space.style.minHeight=box.offsetHeight+"px";
            box.replaceWith(space);
            display.append(enlarged,box);
            dialog.append(close,display);
            dialog.addEventListener("close",()=>{
                space.replaceWith(box);
                enlarged=null;
                dialog.remove();
            });
            document.body.append(dialog);
            dialog.showModal();
            enlarged.scrollLeft=(enlarged.scrollWidth-enlarged.clientWidth)/2;
        });
        refresh();
    }
})();

// Optional examples. Record the moves, then replay them using exact fractions.
(() => {
    "use strict";
    const host = document.querySelector("[data-model-unit]");
    if (!host) return;
    const unit = Number(host.dataset.modelUnit);
    if (unit !== 1 && unit !== 5) return;

    function fraction(n,d=1n) {
        if (!d) throw new RangeError("A fraction needs a nonzero denominator.");
        if (d<0n) {n=-n;d=-d;}
        let a=n<0n?-n:n, b=d;
        while (b) [a,b]=[b,a%b];
        return [n/a,d/a];
    }
    function scalar(text) {
        if (typeof text!=="string" || text.length>128) throw new RangeError("Use a shorter multiplier.");
        const s=text.trim().replace(/−/g,"-").replace(/⁄/g,"/");
        const parts=/^([+-]?\d+)\s*\/\s*([+-]?\d+)$/.exec(s);
        if (parts) return fraction(BigInt(parts[1]),BigInt(parts[2]));
        if (!/^[+-]?(?:\d+\.?\d*|\.\d+)$/.test(s))
            throw new TypeError("Enter an integer, decimal or fraction, such as −2 or 1/3.");
        return fraction(BigInt(s.replace(".","")),10n**BigInt(s.split(".")[1]?.length || 0));
    }
    const times=([a,b],[c,d])=>fraction(a*c,b*d);
    const plus=([a,b],[c,d])=>fraction(a*d+c*b,b*d);
    const fmt=([n,d])=>(String(n)+(d===1n?"":"/"+d)).replace("-","−");
    const name=i=>"R"+"₁₂₃"[i];
    const validIndex=(i,m)=>Number.isInteger(i) && i>=0 && i<m.length;
    function apply(matrix,op) {
        const [action,i,j,text]=op;
        if (!validIndex(i,matrix) || !validIndex(j,matrix)) throw new RangeError("Choose a row in this matrix.");
        if (action!=="scale" && i===j)
            throw new RangeError("Choose two different rows. To multiply just one row, use Scale.");
        const next=matrix.slice();
        if (action==="swap") {
            if (matrix[i].every(([n,d],c)=>matrix[j][c][0]===n && matrix[j][c][1]===d))
                throw new RangeError("These rows are identical. Choose another pair.");
            [next[i],next[j]]=[next[j],next[i]];
        } else if (action==="scale" || action==="add") {
            const k=scalar(text);
            if (action==="scale" && !k[0])
                throw new RangeError("Scaling by zero loses the original equation. Choose a nonzero factor.");
            next[i]=matrix[i].map((v,c)=>action==="scale"?times(k,v):plus(v,times(k,matrix[j][c])));
            if (next[i].some(x=>fmt(x).length>118))
                throw new RangeError("That entry is too long to display. Try a smaller factor or undo a step.");
            if (next[i].every(([n,d],c)=>matrix[i][c][0]===n && matrix[i][c][1]===d))
                throw new RangeError("That move leaves the row unchanged. Choose another factor or row.");
        } else throw new TypeError("Choose a row operation.");
        return next;
    }
    function formula([action,i,j,text]) {
        if (action==="swap") return name(i)+" ↔ "+name(j);
        const k=scalar(text);
        if (action==="scale") return name(i)+" ← "+fmt(k)+" "+name(i);
        const factor=fmt(k).replace("−","");
        return name(i)+" ← "+name(i)+(k[0]<0n?" − ":" + ")+(factor==="1"?"":factor+" ")+name(j);
    }
    // Find the first unfinished pivot. Earlier finished columns have
    // exactly one 1 each, and operations here cannot disturb those 1s.
    function nextPivot(matrix) {
        let r=0;
        for (let c=0;c<matrix[0].length && r<matrix.length;c++) {
            const pos=matrix.findIndex((row,j)=>j>=r && row[c][0]!==0n);
            if (pos<0) continue;
            const where="column "+(c+1);
            if (pos!==r) return [
                "The entry in "+name(r)+", "+where+", is zero. Which row below can supply the next pivot?",
                ["swap",r,pos,""]];
            const [n,d]=matrix[r][c];
            if (n!==d) return [
                "The pivot in "+name(r)+" is "+fmt([n,d])+". Which multiplier turns it into 1?",
                ["scale",r,r,fmt(fraction(d,n))]];
            const other=matrix.findIndex((row,j)=>j!==r && row[c][0]!==0n);
            if (other!==-1) {
                const [a,b]=matrix[other][c];
                return ["In "+where+", the entry of "+name(other)+" is "+fmt([a,b])+". How can the 1 in "+
                    name(r)+" clear it without losing the pivot?",
                    ["add",other,r,fmt([-a,b])]];
            }
            r++;
        }
        return null;
    }
    const cases={
        1:[
            {label:"System A",start:[[1,2,1,6],[2,5,3,17],[1,1,1,4]],key:0,
                result:"All three variables have pivots. The point (−1, 2, 3) satisfies all three original equations.",
                retry:"Each of the first three columns has a pivot and the last has none. Which variables can vary?"},
            {label:"System B",start:[[0,2,-4,6],[1,-1,3,2],[2,0,2,10]],key:1,
                result:"The zero row adds no restriction. Let z = t. Then x = 5 − t and y = 3 + 2t. Substitution in the last equation gives 10 for every t.",
                retry:"Read the last row as an equation. Is there a contradiction? Count variable columns without pivots."},
            {label:"System C",start:[[0,2,-4,6],[1,-1,3,2],[2,0,2,11]],key:2,
                result:"The last row says 0 = 1. The original third left side is the first plus twice the second. That would require 6 + 2 · 2 = 10 on the right. Compare System B.",
                retry:"Look past the divider. Can any choice of variables satisfy the last row?"},
        ],
        5:[
            {label:"Matrix A",start:[[2,1,1,0],[1,3,0,1]],key:1,
                result:"The left block is CA = I. The right block C is the inverse. To check the top left entry, compute 2 · 3/5 − 1/5 = 1.",
                retry:"The operations multiply both halves on the left by C. What did the left block become?"},
            {label:"Matrix B",start:[[2,1,1,0],[4,2,0,1]],key:0,
                result:"The left block has just one pivot. Every row move was reversible, so C is invertible. B has no inverse because B(1, −2) = 0.",
                retry:"One row of the left block is zero. The same row of the right block need not vanish. Which block has only one pivot?"},
        ]
    };
    const start=data=>data.start.map(row=>row.map(x=>fraction(BigInt(x))));
    const inverse=unit===5;
    const lab=document.createElement("section");
    lab.id="row-operations";
    lab.innerHTML='<div class="tabline"><h2></h2></div><div data-moves></div>';
    lab.querySelector("h2").textContent=inverse ? "Row operations on an augmented matrix" : "Row operations on three equations";
    host.append(lab);
    const activities=cases[unit], split=inverse?2:3;
    const views=activities.map(example=>({steps:[],at:0,states:[start(example)]}));
    // Replay in this tab only. These exercises are independent of graded responses.
    const store=["courseflow",document.body.dataset.course,document.body.dataset.edition,"row-operations",unit].join(":");
    let current=0;
    try {
        const previous=JSON.parse(sessionStorage.getItem(store));
        if (previous && validIndex(previous.current,views) && Array.isArray(previous.views)) {
            for (let i=0;i<views.length;i++) {
                const {at,steps}=previous.views[i];
                if (!Array.isArray(steps) || steps.length>150 || !Number.isInteger(at) || at<0 || at>steps.length) continue;
                const states=[start(activities[i])];
                for (const step of steps) {
                    if (!Array.isArray(step) || step.length!==4 || typeof step[3]!=="string") throw new TypeError();
                    states.push(apply(states.at(-1),step));
                }
                views[i]={steps,at,states};
            }
            current=previous.current;
        }
    } catch { /* A new tab or blocked storage needs no saved moves. */ }
    function save() {
        try {
            sessionStorage.setItem(store,JSON.stringify({current,views:views.map(({at,steps})=>({at,steps}))}));
        } catch { /* The matrices and undo stack work in memory. */ }
    }
    mount();
    function mount() {
        const box=lab.querySelector("[data-moves]");
        box.innerHTML='<p data-goal></p><label>Example <select data-case></select></label>'+
            '<div class="row-work"><div><div class="matrix-view" tabindex="0"></div>'+
            '<details class="row-log"><summary></summary><ol tabindex="0"></ol></details></div>'+
            '<div class="row-menu"><div class="row-edit">'+
            '<label>Operation<select data-op><option value="add">Add a multiple</option><option value="scale">Scale</option><option value="swap">Swap</option></select></label>'+
            '<label>Target<select data-target></select></label>'+
            '<label>Factor<input data-factor type="text" placeholder="e.g. −1/2" maxlength="128" value="1" autocomplete="off" spellcheck="false"></label>'+
            '<label>Other row<select data-source></select></label></div><p class="row-rule"></p>'+
            '<p class="row-error" role="alert" hidden></p><div class="row-actions">'+
            '<button type="button" data-apply>Apply</button>'+
            '<button type="button" data-undo>Undo</button>'+
            '<button type="button" data-redo>Redo</button></div>'+
            '<details class="row-hint"><summary>Hint</summary><p></p><details><summary>One possible move</summary><p></p></details></details></div></div>'+
            '<fieldset class="read-matrix" hidden><legend></legend><div class="row-actions"></div><p class="hint-explanation"></p></fieldset>';
        const get=s=>box.querySelector(s);
        const select=get("[data-case]"), op=get("[data-op]"), target=get("[data-target]");
        const source=get("[data-source]"), factor=get("[data-factor]"), error=get(".row-error");
        const log=get(".row-log"), hint=get(".row-hint"), read=get(".read-matrix");
        for (const [i,a] of activities.entries()) select.add(new Option(a.label,i));
        select.selectedIndex=current;
        for (let i=0;i<activities[0].start.length;i++) {
            for (const control of [source,target]) control.add(new Option(name(i),i));
        }
        target.selectedIndex=1;
        const options=inverse?["The left block has rank 1","The left block is I","The right block is singular"]:
            ["One point","A line","No solution","A plane"];
        for (const [i,name] of options.entries()) {
            const b=document.createElement("button");
            b.type="button";
            b.textContent=name;
            b.addEventListener("click",()=>{
                const example=activities[current];
                for (const sibling of b.parentElement.children) sibling.setAttribute("aria-pressed",String(sibling===b));
                const response=get(".read-matrix p");
                response.textContent=i===example.key?example.result:example.retry;
                response.dataset.matched=String(i===example.key);
            });
            get(".read-matrix div").append(b);
        }
        const move=()=>[op.value,target.selectedIndex,source.selectedIndex,op.value==="swap"?"":factor.value];
        function preview() {
            error.hidden=true;
            factor.parentElement.hidden=op.value==="swap";
            source.parentElement.hidden=op.value==="scale";
            const line=get(".row-rule");
            try {line.textContent=formula(move());}
            catch {line.textContent="";}
        }
        function display() {
            const {at,steps,states}=views[current];
            const matrix=states[at], guide=nextPivot(matrix);
            const letter=activities[current].label.slice(-1);
            const subject=inverse?"["+letter+" | I]":"[x, y, z | right side]";
            get("[data-goal]").textContent=inverse?
                "Put "+subject+" in reduced row echelon form. Apply each operation across both blocks. If the right block becomes C, what must the left block be for C to be the inverse?":
                "Put the augmented matrix in reduced row echelon form. Use the column order x, y, z. Then describe all solutions."+
                (current===2?" Compare the last right side with System B.":"");
            const title=at ? "Step "+at+" · "+formula(steps[at-1]) : subject;
            get(".matrix-view").replaceChildren(table(matrix,title,steps[at-1]));
            get("[data-undo]").disabled=!at;
            get("[data-redo]").disabled=at>=steps.length;
            log.hidden=!at;
            get(".row-log summary").textContent="Earlier steps ("+at+")";
            if (log.open) showSteps();
            hint.hidden=!guide;
            hint.open=false;
            get(".row-hint details").open=false;
            read.hidden=!!guide;
            if (guide) {
                get(".row-hint p").textContent=guide[0];
                get(".row-hint details p").textContent=formula(guide[1]);
            } else {
                get(".read-matrix legend").textContent=inverse?"What does the reduced matrix show?":"Which set solves the system?";
                for (const b of get(".read-matrix div").children) b.setAttribute("aria-pressed","false");
                get(".read-matrix p").textContent="";
                delete get(".read-matrix p").dataset.matched;
            }
            preview();
        }
        function table(matrix,title,last) {
            const t=document.createElement("table");
            t.createCaption().textContent=title;
            for (const [i,row] of matrix.entries()) {
                const tr=t.insertRow();
                if (last && (i===last[1] || (last[0]==="swap" && i===last[2]))) tr.className="affected";
                const th=document.createElement("th");
                th.scope="row";
                th.textContent=name(i);
                tr.append(th);
                for (const [j,number] of row.entries()) {
                    const cell=tr.insertCell();
                    if(j===split) cell.className="divider";
                    cell.textContent=fmt(number);
                }
            }
            return t;
        }
        function showSteps() {
            const {at,steps,states}=views[current];
            const ol=get(".row-log ol");
            ol.replaceChildren();
            for (let i=0;i<at;i++) {
                const li=document.createElement("li");
                li.append(table(states[i],"Before "+formula(steps[i])));
                ol.append(li);
            }
        }
        function change() {display();save();}
        function commit() {
            const view=views[current], step=move();
            try {
                if (view.at>=150) throw new RangeError("This example holds 150 steps. Undo a few moves to try a shorter route.");
                const n=apply(view.states[view.at],step);
                view.steps.splice(view.at,Infinity,step);
                view.states.splice(view.at+1,Infinity,n);
                view.at++;
                change();
            } catch(e) {
                error.hidden=false;
                error.textContent=e.message;
            }
        }
        select.addEventListener("change",()=>{current=select.selectedIndex;log.open=false;change();});
        for (const control of [op,target,source,factor]) control.addEventListener("input",preview);
        factor.addEventListener("keydown",e=>{
            if (e.key==="Enter" && !e.isComposing) {e.preventDefault();commit();}
        });
        get("[data-apply]").addEventListener("click",commit);
        get("[data-undo]").addEventListener("click",()=>{views[current].at--;change();});
        get("[data-redo]").addEventListener("click",()=>{views[current].at++;change();});
        log.addEventListener("toggle",()=>{if(log.open) showSteps();});
        display();
    }
})();
