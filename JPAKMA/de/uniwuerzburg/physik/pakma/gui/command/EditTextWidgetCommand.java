package de.uniwuerzburg.physik.pakma.gui.command;

import java.awt.geom.*;

import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;


/**
 * EditTextWidgetCommand
 *
 * Setzt den Text eines Widgets.
 * Hier wird gleichzeitig die Bounds des TextWidgets
 * im Verh�ltnis der Gr��e des alten zum neuen Text
 * ge�ndert.
 *
 * @version $Revision: 1.6 $
 * @see Command
 **/

public class EditTextWidgetCommand extends Command {
    private WidgetModel model;
    private String text;

    public EditTextWidgetCommand( WidgetModel model, String text ) {
        this.model = model;
        this.text = text;
    }

    protected void doIt() {
    	String oldText = model.getString( TextWidget.ATTR_TEXT );
    	if ( text==oldText || text.equals( oldText ) )
            return;
        if ( WidgetFactory.getPrototype( model ) instanceof TextWidget ) {
            double dw = 1.0;
            if ( oldText.length() > 0 )
                dw = (double) text.length() / (double) oldText.length();
            Point2D b = ((TextWidget)WidgetFactory.getPrototype( model )).getBoundsFromModel( model );
            Command cmd = new AlternResizeTransformCommand( model, b.getX() * dw, b.getY() );
            cmd.execute( null );
        }
    	model.setString( TextWidget.ATTR_TEXT, text );
        text = oldText;
    }

    protected void undoIt() {
        doIt();
    }
    
    public String getDescription() {
        return "Set TextWidget text";
    }
}



