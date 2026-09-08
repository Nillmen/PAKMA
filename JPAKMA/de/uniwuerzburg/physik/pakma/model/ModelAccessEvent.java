package de.uniwuerzburg.physik.pakma.model;


public class ModelAccessEvent extends AccessEvent {
    public ModelAccessEvent( Model source, int id, Object key ) {
        super( source, id, key );
    }

    public Model getModel() {
        return (Model)getSource();
    }

    public Object getKey() {
        return getData();
    }
}
