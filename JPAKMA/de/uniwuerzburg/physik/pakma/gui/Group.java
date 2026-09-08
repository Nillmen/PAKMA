package de.uniwuerzburg.physik.pakma.gui;


import java.util.Iterator;

import de.uniwuerzburg.physik.pakma.model.*;

class AbstractGroup {
    protected Model model;
    protected boolean hidden;
    
    public AbstractGroup( Model model ) {
        this.model = model;
    }
    
    public Model getModel() {
        return model;
    }
    
    public String getName() {
        if ( model==null )
            return null;
        Object name = model.get( WidgetModel.ATTR_DISPLAY_NAME );
        if ( name==null )
            return model.getName();
        else
            return name.toString();
    }
    
    public void setName( String name ) {
        if ( model!=null )
            model.put( WidgetModel.ATTR_DISPLAY_NAME, name );
    }
    
    public boolean isHidden() {
        if ( model!=null ) {
            Object o = model.get( WidgetModel.ATTR_HIDDEN );
            try {
                hidden = o==null?false:((Integer)o).intValue()!=0;
            } catch ( Exception e ) {
                hidden = false;
            }
        }
        return hidden;
    }
    
    public void setHidden( boolean b ) {
        if ( model!=null ) {
            if ( b )
                model.put( WidgetModel.ATTR_HIDDEN, new Integer( 1 ) );
            else
                model.remove( WidgetModel.ATTR_HIDDEN );
        }
        hidden = b;
    }
    
    public void addModel( Model widget ) {
        if ( model!=null )
            model.put( widget.getName(), new Boolean( true ) );
    }
    
    public void removeModel( Model widget ) {
        if ( model!=null )
            model.remove( widget.getName() );
    }
    
    public boolean hasModel( Model widget ) {
        if ( model!=null )
            return model.get( widget.getName() )!=null;
        else
            return false;
    }
    
    public String toString() {
        return getName();
    }
}

public class Group extends AbstractGroup {

    public Group( Model model ) {
        super( model );
    }

    public void setHidden( boolean b ) {
        super.setHidden( b );
        setAllHidden( b );
    }

    protected void setAllHidden( boolean b ) {
        Document doc = model.getDocument();
        if ( doc==null )
            return;

        Iterator i = model.getIterator();
        
        while ( i.hasNext() ) {
            Object o = i.next();
            Model m = doc.get( o.toString() );
            if ( m!=null && (m instanceof WidgetModel) ) {
                WidgetModel wm = (WidgetModel)m;
                wm.setBoolean( WidgetModel.ATTR_HIDDEN, b );
            }
        }
    }
}
