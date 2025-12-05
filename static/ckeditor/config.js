// static/ckeditor/config.js
CKEDITOR.editorConfig = function(config) {
    // Define changes to default configuration here.
    // For complete reference see:
    // http://docs.ckeditor.com/#!/api/CKEDITOR.config

    // The toolbar groups arrangement, optimized for two toolbar rows.
    config.toolbarGroups = [
        { name: 'clipboard', groups: [ 'clipboard', 'undo' ] },
        { name: 'editing', groups: [ 'find', 'selection', 'spellchecker' ] },
        { name: 'links' },
        { name: 'insert' },
        { name: 'forms' },
        { name: 'tools' },
        { name: 'document', groups: [ 'mode', 'document', 'doctools' ] },
        { name: 'others' },
        '/',
        { name: 'basicstyles', groups: [ 'basicstyles', 'cleanup' ] },
        { name: 'paragraph', groups: [ 'list', 'indent', 'blocks', 'align', 'bidi' ] },
        { name: 'styles' },
        { name: 'colors' },
        { name: 'about' }
    ];

    // Remove some buttons provided by the standard plugins, which are
    // not needed in the Standard(s) toolbar.
    config.removeButtons = 'Underline,Subscript,Superscript';

    // Set the most common block elements.
    config.format_tags = 'p;h1;h2;h3;h4;pre';

    // Simplify the dialog windows.
    config.removeDialogTabs = 'image:advanced;link:advanced';

    // Allow any HTML content
    config.allowedContent = true;

    // Disable content filtering
    config.allowedContent = true;
    config.extraAllowedContent = '*(*);*{*}';

    // YouTube plugin configuration
    config.youtube_responsive = true;
    config.youtube_privacy = false;
    config.youtube_related = false;
    config.youtube_width = '640';
    config.youtube_height = '480';

    // Code snippet plugin
    config.codeSnippet_theme = 'monokai_sublime';

    // Image upload configuration
    config.filebrowserUploadUrl = '/ckeditor/upload/';
    config.filebrowserBrowseUrl = '/ckeditor/browse/';

    // Auto grow settings
    config.autoGrow_onStartup = true;
    config.autoGrow_minHeight = 300;
    config.autoGrow_maxHeight = 800;
    config.autoGrow_bottomSpace = 50;

    // Language
    config.language = 'ru';

    // UI color
    config.uiColor = '#f8f9fa';

    // Extra plugins
    config.extraPlugins = 'youtube,image2,uploadimage,codesnippet';
};