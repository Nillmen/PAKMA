package de.uniwuerzburg.physik.pakma.gui.command;

import java.util.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.graphwidget.*;
import de.uniwuerzburg.physik.pakma.model.*;
import java.awt.geom.Point2D;

/**
 *
 * Dieses Command fuegt dem model einer bestimmten Kurve
 * eines GraphWidget einen neuen Punkt hinzu.
 *
 * Das Command prueft nicht, ob die graphID existiert.
 *
 * Nummerierung der Punkte: 0..m
 *
 * @version $Revision: 1.7 $
 * @see Command
 **/

public class GraphAddPointCommand extends Command {
    private WidgetModel model;
    private Point2D newPoint;
    private int graphID;

    public GraphAddPointCommand( WidgetModel model, int graphID, Point2D newPoint ) {
        this.model = model;
        this.graphID = graphID;
        this.newPoint = newPoint;
    }

    protected void doIt() {
        if ( newPoint!=null ) {
            String id = GraphWidget.ATTR_CURVES + graphID + GraphWidget.INFIX;
            String s_attr = WidgetModel.TEMP_PREFIX + id + GraphWidget.ATTR_POINTARRAY;
            Vector vector;
            if ( model.contains( s_attr ) ) {
                Object obj = model.get( s_attr );
                if ( obj instanceof Vector ) vector = (Vector)obj;
                else vector = new Vector();
            } else vector = new Vector();
            vector.add( newPoint );
            model.beginTransaction();
            model.put( s_attr, vector );
            //---
            //model.assignGroup( s_attr, GraphWidget.GROUP_POINTARRAY );
            //---
            model.endTransaction();
        }
    }

    protected void undoIt() {
        doIt();
    }

    public String getDescription() {
        return "add new point to GraphWidget";
    }
}
