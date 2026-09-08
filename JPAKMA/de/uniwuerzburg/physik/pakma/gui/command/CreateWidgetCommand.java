package de.uniwuerzburg.physik.pakma.gui.command;

import java.util.*;
import java.awt.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.model.*;

/**
 * Describe class <code>CreateWidgetCommand</code> here.
 *
 * @version $Revision: 1.11 $
 * @see Command
 **/

public class CreateWidgetCommand extends Command {
    private final static Color defColor = new Color( 50, 0, 255 );
    private Document doc;
    private Widget proto;
    private WidgetModel model;
    private Point pos;
    private Dimension size;
    private String pid;

    public CreateWidgetCommand( Point pos, Document doc,
                                Widget prototype, String panelID ) {
        this.pos = pos;
        this.doc = doc;
        this.proto = prototype;
        this.pid = panelID;
        this.size = null;
    }

    public CreateWidgetCommand( Rectangle bounds, Document doc,
                                Widget prototype, String panelID ) {
        this.pos = bounds.getLocation();
        this.size = bounds.getSize();
        this.doc = doc;
        this.proto = prototype;
        this.pid = panelID;
    }

    protected void doIt() {
        // eindeutigen Objektnamen erzeugen
        String prefix = proto.getPreferredName();
        if ( prefix==null )
            prefix = proto.getClass().getName();
        String name = doc.getDefaultName( prefix );
        // neues WidgetModel erzeugen
        model = new WidgetModel( doc, name );
        if ( proto.getModel()!=null ) {
            // ... duplizieren
            Model pm = proto.getModel();
            Iterator i = pm.getIterator();
            while ( i.hasNext() ) {
                Object key = i.next();
                model.put( key, pm.get( key ) );
            }
            model.setPanelID( pid );
//             Command cmd = proto.getMoveCommand( model,
//                                                 pos.getX(), pos.getY() );
//             if ( cmd!=null )
//                 cmd.execute( null );
        } else {
            // ... initialisieren
            model.setString( WidgetModel.ATTR_CLASS,
                             proto.getClass().getName() );
            model.setPanelID( pid );
            proto.initializeModel( model, pos, size );
        }
        // ... und im Document ablegen
        doc.put( model );
    }

    protected void undoIt() {
        if ( model!=null )
            doc.remove( model );
        model = null;
    }

    public WidgetModel getModel() {
        return model;
    }

    public String getDescription() {
        return "Create widget";
    }
}

