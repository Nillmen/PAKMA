package de.uniwuerzburg.physik.pakma.gui.command;

import java.awt.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.model.*;


/**
 *
 * @version $Revision: 1.4 $
 **/

public class CreateConnectionCommand extends Command {
    private Document doc;
    private String pid;
    private WidgetModel fromModel;
    private String fromKey;
    private WidgetModel toModel;
    private String toKey;
    private WidgetModel model;

    public CreateConnectionCommand( Document doc,
                                    String panelID,
                                    WidgetModel fromModel,
                                    String fromKey,
                                    WidgetModel toModel,
                                    String toKey ) {
        this.doc = doc;
        this.pid = panelID;
        this.fromModel = fromModel;
        this.fromKey = fromKey;
        this.toModel = toModel;
        this.toKey = toKey;
    }

    protected void doIt() {
        if ( model==null ) {
            // eindeutigen Objektnamen erzeugen
            Widget proto = new ConnectionWidget();
            String name = doc.getDefaultName( proto.getClass().getName() );
            // neues WidgetModel erzeugen
            model = new WidgetModel( doc, name );
            // ... initialisieren
            model.setString( WidgetModel.ATTR_CLASS,
                             proto.getClass().getName() );
            model.setPanelID( pid );
            model.setString( ConnectionWidget.ATTR_FROM,
                             termName( fromModel, fromKey ) );
            model.setString( ConnectionWidget.ATTR_TO,
                             termName( toModel, toKey ) );
            Color color = proto.getPreferredColor();
            if ( color!=null )
                model.setColor( WidgetModel.ATTR_COLOR, color );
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

    protected void setModel( WidgetModel model ) {
        this.model = model;
    }

    protected String termName( WidgetModel model, String key ) {
        return model.getName()+ConnectionWidget.TERM_SEP+key;
    }

    public String getDescription() {
        return "Create connection";
    }
}

