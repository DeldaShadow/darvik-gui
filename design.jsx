function drawDesign(spec, ps) {
    var w = spec[0], h = spec[1], layers = spec[2];
    var doc = ps ? app.documents.add(UnitValue(w,"px"), UnitValue(h,"px"), 72,
        "Darvik", NewDocumentMode.RGB, DocumentFill.TRANSPARENT)
        : app.documents.add(DocumentColorSpace.RGB, w, h);
    var top = ps ? 0 : doc.artboards[0].artboardRect[1];
    var old = ps ? app.preferences.rulerUnits : null;
    try {
        if (ps) app.preferences.rulerUnits = Units.PIXELS;
        for (var i=0; i<layers.length; i++) {
            var l=layers[i], x=l[1], y=l[2], a=l[3], b=l[4], hex=l[5];
            var c=ps ? new SolidColor() : new RGBColor();
            var rgb=ps ? c.rgb : c;
            rgb.red=parseInt(hex.substr(0,2),16);
            rgb.green=parseInt(hex.substr(2,2),16);
            rgb.blue=parseInt(hex.substr(4,2),16);
            var item;
            if (ps) {
                item = i ? doc.artLayers.add() : doc.activeLayer;
                if (l[0]=="text") {
                    item.kind=LayerKind.TEXT;
                    item.textItem.contents=l[6];
                    item.textItem.size=UnitValue(a,"pt");
                    item.textItem.position=[x,y];
                    item.textItem.color=c;
                } else {
                    var points=[[x,y],[x+a,y],[x+a,y+b],[x,y+b]];
                    if (l[0]=="circle") {
                        points=[];
                        for(var j=0;j<96;j++){
                            var t=j*Math.PI/48;
                            points.push([x+a*(1+Math.cos(t))/2,y+b*(1+Math.sin(t))/2]);
                        }
                    }
                    doc.selection.select(points);
                    doc.selection.fill(c);
                    doc.selection.deselect();
                }
            } else if (l[0]=="text") {
                item=doc.textFrames.pointText([x,top-y]);
                item.contents=l[6];
                item.textRange.characterAttributes.size=a;
                item.textRange.characterAttributes.fillColor=c;
            } else {
                item=l[0]=="circle" ? doc.pathItems.ellipse(top-y,x,a,b)
                    : doc.pathItems.rectangle(top-y,x,a,b);
                item.stroked=false;
                item.filled=true;
                item.fillColor=c;
            }
            item.name=l[0]+" "+(i+1);
        }
    } finally {
        if(ps) app.preferences.rulerUnits=old;
    }
    return "created";
}
