package de.uniwuerzburg.physik.pakma.gui.command;

import java.util.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.graphwidget.*;
import de.uniwuerzburg.physik.pakma.model.*;

/**
 *
 * Dieses Command l�scht die Messdaten einer bestimmten
 * Kurve eines GraphWidget - d.h. nur die Punkte werden
 * geloescht, nicht das Kurvenobjekt und seine Eigenschaften.
 *
 * @version $Revision: 1.7 $
 * @see Command
 **/

public class GraphClearCommand extends Command {
    private WidgetModel model;
    private int graphID;
    private Object data = null;


    public GraphClearCommand( WidgetModel model, int graphID ) {
        this.model = model;
        this.graphID = graphID;
    }

    protected void doIt() {
        String s_attr = GraphWidget.attrCurveData( graphID );
        if ( model.contains( s_attr ) )
            data = model.remove( s_attr );
        else
            data = null;
    }

    protected void undoIt() {
        model.put( GraphWidget.attrCurveData( graphID ), data );
    }

    public String getDescription() {
        return "clear graph";
    }
}
