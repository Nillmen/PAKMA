package de.uniwuerzburg.physik.pakma.pme.script;


public class ModelDataObj extends VarDataObj {
    ModelTable.ModelEntry data;

    public ModelDataObj( ModelTable.ModelEntry entry ) {
        super( null );
        this.data = entry;
    }

    public ModelTable.ModelEntry getData() {
        return data;
    }

    public String getType() {
        return "widget";
    }

    public boolean isTrue() {
        return data!=null&&data.getModel()!=null;
    }

    public boolean isConst() {
        return false;
    }

    public long getIntValue() {
        return 0;
    }

    public double getRealValue() {
        return 0.0;
    }

    public String getStringValue() {
        return toString();
    }

    public DataObj getValue() {
        return this;
    }

    public void setValue( DataObj value ) {
    }

    public String getName() {
        return data==null?"":data.getName();
    }

    public String toString() {
        return "<"+getName()+">";
    }
}
