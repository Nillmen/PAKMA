package de.uniwuerzburg.physik.pakma.gui.command;

import java.awt.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.model.*;


/**
 * Describe class <code>PasteWidgetCommand</code> here.
 *
 * @version $Revision: 1.4 $
 * @see Command
 **/

public class PasteWidgetCommand extends Command {
    protected Document doc;
    protected View view;
    protected WidgetModel model;

    public PasteWidgetCommand( View view, Document doc ) {
        this.view = view;
        this.doc = doc;
    }

    protected void doIt() {
        Object o = view.getAttribute( View.VIEW_ATTR_CLIPBOARD );
        if ( o instanceof WidgetModel ) { 
            model = (WidgetModel)o;

//             model.remove( WidgetModel.TEMP_PREFIX+"widget" );
//             if ( doc.contains( model ) )
//                 model.setName( doc.getDefaultName( model.getName() ) );
//             doc.put( model );

            Point p = new Point( 10, 10 );
            Widget w = WidgetFactory.getPrototype( model );
            Command cmd = new CreateWidgetCommand( p,
                                                   doc,
                                                   w,
                                                   model.getPanelID() );
            getCommandProcessor().execute( cmd );
        } else
            model = null;
    }

    protected void undoIt() {
//         if ( model!=null )
//             doc.remove( model );
    }

    public String getDescription() {
        return "Paste widget";
    }
}


