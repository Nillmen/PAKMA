package de.uniwuerzburg.physik.pakma.pme.script;

import de.uniwuerzburg.physik.pakma.model.*;

public abstract class WidgetFunctionNode extends VarArgFunctionNode
    implements MethodNode {
    private ModelTable.ModelEntry modelEntry = null;

    public void attach( ModelTable.ModelEntry modelEntry ) {
        this.modelEntry = modelEntry;
    }

    protected WidgetModel getModel() {
        return (WidgetModel)modelEntry.getModel();
    }

    protected WidgetModel getModel( DataObj obj ) {
        if ( obj instanceof ModelDataObj ) {
            Model m = ((ModelDataObj)obj).getData().getModel();
            if ( m instanceof WidgetModel )
                return (WidgetModel)m;
            else
                return null;
        } else
            return null;
    }

    protected DataObj getAttribute( Model model, Object key ) {
        if ( model==null )
            return DataObj.NULL;
        else {
            Object o = model.get( key );
            if ( o==null )
                return DataObj.NULL;
            else if ( o instanceof Integer )
                return new IntDataObj( ((Integer)o).intValue() );
            else if ( o instanceof Double )
                return new RealDataObj( ((Double)o).doubleValue() );
            else
                return new StringDataObj( o.toString() );
        }
    }

    protected void setAttribute( Model model, Object key, DataObj value ) {
        if ( model==null )
            return;
        if ( value==DataObj.NULL )
            model.remove( key );
        else {
            if ( value instanceof IntDataObj )
                model.put( key, new Integer( (int)value.getIntValue() ) );
            else if ( value instanceof RealDataObj )
                model.put( key, new Double( value.getRealValue() ) );
            else
                model.put( key, value.getStringValue() );
        }
    }

    public DataObj eval() {
        if ( modelEntry!=null )
            return eval( getModel() );
        else
            return DataObj.NULL;
    }

    public DataObj eval( DataObj obj ) {
        WidgetModel wm = getModel( obj );
        if ( wm!=null )
            return eval( wm );
        else
            return obj;
    }

    abstract protected DataObj eval( WidgetModel wm );
}
