package io.github.jeremybcook.nestedbuilder;

import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Method;
import java.util.Objects;
import java.util.function.Consumer;

public abstract class NestedBuilder<T, V> {
    
    public T done() {
        if (parent == null) {
            throw new IllegalStateException("Parent builder is required");
        }
        V value = this.build();
        if (attachment != null) {
            attachment.accept(value);
            return parent;
        }
        try {
            if (value == null) {
                throw new IllegalStateException("An attachment callback is required for a null value");
            }
            String methodName = camelToSnake(value.getClass().getSimpleName());
            Method method = parent.getClass().getDeclaredMethod(methodName, value.getClass());
            method.invoke(parent, value);
        }
        catch (NoSuchMethodException | IllegalAccessException | InvocationTargetException e) {
            throw new IllegalStateException("Unable to attach nested builder result", e);
        }
        return parent;
    }

    public abstract V build();

    protected T parent;
    private Consumer<? super V> attachment;

    /**
     * @param parent
     * @return
     */
    @SuppressWarnings("unchecked")
    public <P extends NestedBuilder<T, V>> P withParentBuilder(T parent) {
        this.parent = Objects.requireNonNull(parent, "parent");
        this.attachment = null;
        return (P) this;
    }

    @SuppressWarnings("unchecked")
    public <P extends NestedBuilder<T, V>> P withParentBuilder(T parent, Consumer<? super V> attachment) {
        this.parent = Objects.requireNonNull(parent, "parent");
        this.attachment = Objects.requireNonNull(attachment, "attachment");
        return (P) this;
    }

    // private String camelToSnake(String camel) {
    //     return camel.replaceAll("([a-z])([A-Z]+)", "$1_$2").toLowerCase();
    // }

    // if the above doesn't work, this one should
    private String camelToSnake(String camel) {
        String snake = "";

        for (int i = 0; i < camel.length(); i++) {
            char c = camel.charAt(i);
            if (Character.isUpperCase(c)) {
                snake += "_" + Character.toLowerCase(c);
            } else {
                snake += c;
            }
        }

        return snake;
    }
}
